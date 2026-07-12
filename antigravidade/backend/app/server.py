import os
import uvicorn
import asyncio
import shutil
import json
import re
import hmac
import secrets
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from google.genai import types

# Load environment variables from the Aido project, regardless of the shell cwd.
ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.env"))
load_dotenv(dotenv_path=ENV_PATH)
DEFAULT_GEMINI_MODEL = os.getenv("AIDO_GEMINI_MODEL", "gemini-3.5-flash")
FALLBACK_GEMINI_MODEL = os.getenv("AIDO_GEMINI_FALLBACK_MODEL", "gemini-3.1-flash-lite")

# Add project root to PATH for ffmpeg
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if os.path.exists(os.path.join(PROJECT_ROOT, "ffmpeg.exe")):
    print(f"Adding {PROJECT_ROOT} to PATH for ffmpeg")
    os.environ["PATH"] = PROJECT_ROOT + os.pathsep + os.environ["PATH"]

# Import sub-agents for manual orchestration
from app.create.subagents.transcription.agent import transcription_agent
from app.create.subagents.structuring.agent import structuring_agent
from app.create.subagents.mastering.agent import mastering_agent
from app.create.subagents.json_converter.agent import json_converter_agent
from app.create.subagents.writer.agent import writer_agent

from google.adk.runners import InMemoryRunner
from google.adk.agents import Agent

from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Aido Agent API")

ACCESS_PASSWORD = os.getenv("AIDO_ACCESS_PASSWORD", "")
ACCESS_SESSION = os.getenv("AIDO_ACCESS_SESSION", secrets.token_urlsafe(32))

@app.middleware("http")
async def require_session(request: Request, call_next):
    """Protect every API and generated file when the launcher enables access control."""
    if not ACCESS_PASSWORD or request.url.path in {"/health", "/auth/status", "/auth/login"}:
        return await call_next(request)
    supplied = request.cookies.get("aido_session", "")
    if not hmac.compare_digest(supplied, ACCESS_SESSION):
        return JSONResponse(status_code=401, content={"detail": "Autenticação necessária"})
    return await call_next(request)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data"))
# ... (rest of directory setup)

# Mount static files
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")
UPLOAD_DIR = os.path.join(DATA_DIR, "entrada")
OUTPUT_DIR = os.path.join(DATA_DIR, "saida")
MANUALS_DIR = os.path.join(OUTPUT_DIR, "docx")
TRANSCRIPTS_DIR = os.path.join(OUTPUT_DIR, "txt")
PDFS_DIR = os.path.join(OUTPUT_DIR, "pdf")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(MANUALS_DIR, exist_ok=True)
os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)
os.makedirs(PDFS_DIR, exist_ok=True)

# In-memory storage
manuals_db = {}

# --- Pydantic Models ---
class PipelineRunRequest(BaseModel):
    doc_id: str
    title: Optional[str] = None
    text_content: Optional[str] = None
    file_token: Optional[str] = None
    template_token: Optional[str] = None # New
    instructions: Optional[str] = None

class ManualUpdate(BaseModel):
    content: str

class LoginRequest(BaseModel):
    password: str

def build_docx_from_markdown(content: str, output_path: str):
    """Generate a readable DOCX using the core ABNT presentation conventions."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt
    
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)
    section.bottom_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.space_after = Pt(0)

    for style_name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style.font.color.rgb = None
        style.font.bold = True
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(18 if style_name == "Heading 1" else 12)
        style.paragraph_format.space_after = Pt(6)
    doc.styles["Title"].font.size = Pt(16)
    doc.styles["Heading 1"].font.size = Pt(12)
    doc.styles["Heading 2"].font.size = Pt(12)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)

    def add_inline_markdown(paragraph, text: str):
        chunks = re.split(r"(\*\*.+?\*\*)", text)
        for chunk in chunks:
            if chunk.startswith("**") and chunk.endswith("**"):
                run = paragraph.add_run(chunk[2:-2])
                run.bold = True
            elif chunk:
                paragraph.add_run(chunk)

    def add_body_paragraph(text: str, style=None, first_indent=True):
        paragraph = doc.add_paragraph(style=style)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.first_line_indent = Cm(1.25) if first_indent else Cm(0)
        paragraph.paragraph_format.space_after = Pt(0)
        add_inline_markdown(paragraph, text)
        return paragraph
    
    lines = content.split('\n')
    for raw_line in lines:
        indentation = len(raw_line) - len(raw_line.lstrip())
        line = raw_line.strip()
        if not line:
            continue
            
        if line.startswith('# '):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(24)
            run = p.add_run(line[2:].strip())
            run.font.name = "Arial"
            run.font.size = Pt(16)
            run.font.bold = True
        elif line.startswith('## '):
            doc.add_heading(line[3:].strip().upper(), 1)
        elif line.startswith('### '):
            doc.add_heading(line[4:].strip(), 2)
        elif re.match(r"^\d+[.)]\s+", line):
            text = re.sub(r"^\d+[.)]\s+", "", line)
            add_body_paragraph(text, style="List Number", first_indent=False)
        elif line.startswith('- ') or line.startswith('* '):
            style = "List Bullet 2" if indentation >= 2 else "List Bullet"
            add_body_paragraph(line[2:], style=style, first_indent=False)
        else:
            add_body_paragraph(line)
    
    doc.save(output_path)
    return output_path

# --- Helper to run an ad-hoc agent ---
async def run_adhoc_agent(name: str, instruction: str, content: str, model: str = DEFAULT_GEMINI_MODEL) -> str:
    msg = types.Content(role="user", parts=[types.Part(text=content)])
    model_candidates = [model]
    if FALLBACK_GEMINI_MODEL and FALLBACK_GEMINI_MODEL != model:
        model_candidates.append(FALLBACK_GEMINI_MODEL)
    last_error = None

    for candidate in model_candidates:
        for attempt in range(2):
            agent = Agent(
                name=name,
                model=candidate,
                instruction=instruction,
                generate_content_config=types.GenerateContentConfig(temperature=0.1),
            )
            runner = InMemoryRunner(agent=agent, app_name=name)
            session_id = f"sess_{name}_{os.urandom(4).hex()}"
            await runner.session_service.create_session(
                session_id=session_id, user_id="system", app_name=name
            )
            response_text = ""

            try:
                async for event in runner.run_async(
                    user_id="system", session_id=session_id, new_message=msg
                ):
                    if not event.content or not event.content.parts:
                        continue
                    event_text = "".join(part.text or "" for part in event.content.parts)
                    if event_text and event.is_final_response():
                        response_text = event_text
                if response_text.strip():
                    return response_text
                last_error = RuntimeError(f"O agente {name} não retornou conteúdo textual.")
            except Exception as exc:
                last_error = exc
                status_code = getattr(exc, "status_code", None)
                error_text = str(exc)
                is_quota_error = status_code == 429 or "429" in error_text or "RESOURCE_EXHAUSTED" in error_text
                retryable = is_quota_error or status_code in {500, 502, 503, 504}
                if not retryable:
                    raise
                # Daily/request quota will not recover by repeating the same model.
                # Move immediately to the configured fallback model.
                if is_quota_error:
                    break
            await asyncio.sleep(2 * (attempt + 1))

    raise RuntimeError(
        f"O agente {name} ficou indisponível após tentativas com os modelos configurados: {last_error}"
    )

# --- Endpoints ---

@app.get("/auth/status")
def auth_status(request: Request):
    authenticated = not ACCESS_PASSWORD or hmac.compare_digest(
        request.cookies.get("aido_session", ""), ACCESS_SESSION
    )
    return {"required": bool(ACCESS_PASSWORD), "authenticated": authenticated}

@app.post("/auth/login")
def auth_login(payload: LoginRequest):
    if ACCESS_PASSWORD and not hmac.compare_digest(payload.password, ACCESS_PASSWORD):
        raise HTTPException(status_code=401, detail="Senha incorreta")
    response = JSONResponse({"authenticated": True})
    response.set_cookie(
        "aido_session", ACCESS_SESSION, httponly=True, secure=True,
        samesite="strict", max_age=60 * 60 * 12
    )
    return response

@app.get("/health")
@app.get("/system/status")
def health_check():
    return {
        "status": "ok", 
        "agent": "Aido Orchestrator",
        "postgres": "inactive",
        "whisper": "ready",
        "adk": "ready" if os.getenv("GOOGLE_API_KEY") else "error"
    }

@app.get("/system/config")
def system_config():
    return {
        "models": [
            {"id": DEFAULT_GEMINI_MODEL, "name": "Gemini 3.5 Flash"},
            {"id": FALLBACK_GEMINI_MODEL, "name": "Gemini 3.1 Flash Lite"},
        ],
        "default_model": DEFAULT_GEMINI_MODEL,
    }

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), doc_id: str = Form(...)):
    try:
        original_filename = os.path.basename(file.filename or "arquivo")
        safe_filename = re.sub(r"[^A-Za-z0-9._-]+", "_", original_filename)
        safe_doc_id = re.sub(r"[^A-Za-z0-9_-]+", "_", doc_id)
        file_path = os.path.join(UPLOAD_DIR, f"{safe_doc_id}_{safe_filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "filename": original_filename,
            "transcription": "",
            "text_content": "",
            "file_token": file_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/pipeline/run")
async def run_pipeline(request: PipelineRunRequest):
    """
    Runs the pipeline steps manually to allow for fine-grained progress streaming
    and handling of different input cases (Video vs Text).
    """
    async def event_generator():
        try:
            yield f"event: init\ndata: \"Pipeline started for {request.doc_id}\"\n\n"
            
            current_context = ""
            transcript_path = None
            
            # --- STEP 1: TRANSCRIPTION ---
            if request.file_token:
                yield f'event: progress\ndata: {{"stage": "TRANSCRIPTION", "progress": 10, "log": "Iniciando transcrição do vídeo..."}}\n\n'
                
                from app.create.subagents.transcription.tools.transcribe_video import transcribe_video
                
                transcription_result = await transcribe_video(request.file_token)
                
                if transcription_result.startswith("Error"):
                     raise Exception(transcription_result)
                
                current_context = transcription_result
                
                # Save transcript
                transcript_filename = f"{request.doc_id}_transcript.txt"
                transcript_path_abs = os.path.join(TRANSCRIPTS_DIR, transcript_filename)
                with open(transcript_path_abs, "w", encoding="utf-8") as f:
                    f.write(current_context)
                transcript_path = f"/data/saida/txt/{transcript_filename}"
                
                yield f'event: progress\ndata: {{"stage": "TRANSCRIPTION", "progress": 25, "log": "Transcrição concluída."}}\n\n'
                
            elif request.text_content:
                yield f'event: progress\ndata: {{"stage": "TRANSCRIPTION", "progress": 25, "log": "Usando texto fornecido (Pular Transcrição)."}}\n\n'
                current_context = request.text_content
            else:
                 if request.instructions:
                     yield f'event: progress\ndata: {{"stage": "TRANSCRIPTION", "progress": 25, "log": "Usando instruções como conteúdo base."}}\n\n'
                     current_context = request.instructions
                 else:
                     raise Exception("Nenhum conteúdo fornecido (Vídeo, Texto ou Instruções).")

            if request.instructions and request.instructions != current_context:
                current_context += f"\n\nINSTRUÇÕES ADICIONAIS:\n{request.instructions}"

            source_context = current_context

            # --- STEP 2: STRUCTURING ---
            yield f'event: progress\ndata: {{"stage": "STRUCTURING", "progress": 40, "log": "Estruturando conteúdo..."}}\n\n'
            
            print(f"[DEBUG] Before Structuring - Length: {len(current_context)}, Preview: {current_context[:200]}")
            structuring_prompt = (
                "Organize fielmente o conteúdo a seguir em uma estrutura lógica de manual. "
                "Não invente fatos, etapas, riscos ou requisitos ausentes. Preserve nomes, "
                "números e decisões do áudio. Sinalize lacunas como [VALIDAR].\n\n"
                f"CONTEÚDO:\n{current_context}"
            )
            structured_text = await run_adhoc_agent("StructuringAgent", "Você é um especialista em estruturação de manuais técnicos.", structuring_prompt)
            current_context = structured_text
            print(f"[DEBUG] After Structuring - Length: {len(current_context)}, Preview: {current_context[:200]}")
            
            yield f'event: progress\ndata: {{"stage": "STRUCTURING", "progress": 55, "log": "Estruturação concluída."}}\n\n'

            # --- STEP 3: MASTERING ---
            yield f'event: progress\ndata: {{"stage": "MASTERING", "progress": 65, "log": "Aplicando diretrizes Bosch..."}}\n\n'
            
            mastering_prompt = (
                "Revise o texto técnico abaixo sem alterar seu sentido. Priorize precisão, "
                "clareza, rastreabilidade e linguagem impessoal. Não atribua normas, políticas "
                "ou terminologia corporativa que não estejam na fonte.\n\n"
                f"CONTEÚDO:\n{current_context}"
            )
            mastered_text = await run_adhoc_agent("MasteringAgent", "Você é um revisor técnico rigoroso e não inventa informações.", mastering_prompt)
            current_context = mastered_text
            print(f"[DEBUG] After Mastering - Length: {len(current_context)}, Preview: {current_context[:200]}")
            
            yield f'event: progress\ndata: {{"stage": "MASTERING", "progress": 75, "log": "Masterização concluída."}}\n\n'

            # --- STEP 4: CONTENT GENERATION ---
            yield f'event: progress\ndata: {{"stage": "JSON_CONVERTER", "progress": 80, "log": "Gerando conteúdo final..."}}\n\n'
            
            manual_docx_path = "/placeholder.docx"
            markdown_content_for_ui = ""
            
            if request.template_token:
                # --- TEMPLATE MODE (JSON) ---
                yield f'event: progress\ndata: {{"stage": "JSON_CONVERTER", "progress": 82, "log": "Preenchendo template personalizado..."}}\n\n'
                
                json_prompt = (
                    "Você é um assistente especializado em estruturar dados para geração de documentos automáticos.\n"
                    "Sua tarefa é converter o manual técnico fornecido em um objeto JSON estritamente formatado.\n"
                    "Este JSON será usado para preencher um template Word (.docx).\n\n"
                    "ESTRUTURA OBRIGATÓRIA:\n"
                    "{\n"
                    "  \"titulo\": \"Título do Manual\",\n"
                    "  \"introducao\": \"Texto introdutório completo...\",\n"
                    "  \"capitulos\": [\n"
                    "    {\n"
                    "      \"titulo\": \"Título do Capítulo 1\",\n"
                    "      \"conteudo\": \"Conteúdo detalhado do capítulo...\"\n"
                    "    },\n"
                    "    ...\n"
                    "  ]\n"
                    "}\n\n"
                    "REGRAS:\n"
                    "1. Responda APENAS com o JSON válido. Sem markdown, sem explicações.\n"
                    "2. O conteúdo deve ser rico e detalhado.\n"
                    "3. Mantenha a terminologia técnica da Bosch.\n\n"
                    f"CONTEÚDO DE ENTRADA:\n{current_context}"
                )
                
                json_text = await run_adhoc_agent("JsonAgent", "Você é um conversor JSON rigoroso.", json_prompt)
                json_text = json_text.replace("```json", "").replace("```", "").strip()
                
                try:
                    data = json.loads(json_text)
                    markdown_content_for_ui = f"# {data.get('titulo', 'Manual')}\n\n"
                    markdown_content_for_ui += f"{data.get('introducao', '')}\n\n"
                    for cap in data.get('capitulos', []):
                        markdown_content_for_ui += f"## {cap.get('titulo', 'Capítulo')}\n\n"
                        markdown_content_for_ui += f"{cap.get('conteudo', '')}\n\n"
                except json.JSONDecodeError:
                    print("[ERROR] Failed to parse JSON for Markdown conversion. Sending raw text.")
                    markdown_content_for_ui = current_context

                # Generate DOCX using Template
                yield f'event: progress\ndata: {{"stage": "WRITER", "progress": 90, "log": "Gerando arquivo DOCX (Template)..."}}\n\n'
                from app.create.subagents.writer.tools.write_docx import write_docx
                
                print(f"[DEBUG] Using custom template: {request.template_token}")
                writer_result = await write_docx(json_text, request.template_token, MANUALS_DIR)
                
                if writer_result["status"] == "success":
                    manual_docx_path = f"/data/saida/docx/{os.path.basename(writer_result['output_path'])}"
                else:
                    template_error = writer_result.get("message", "erro desconhecido")
                    payload = json.dumps({
                        "stage": "WRITER",
                        "progress": 95,
                        "log": f"Erro no template: {template_error}",
                    })
                    yield f"event: progress\ndata: {payload}\n\n"

            else:
                # --- STANDARD MODE (Markdown) ---
                yield f'event: progress\ndata: {{"stage": "JSON_CONVERTER", "progress": 82, "log": "Gerando manual padrão (Markdown)..."}}\n\n'
                
                markdown_prompt = (
                    "Você é um redator técnico sênior. Produza um manual fiel à fonte, "
                    "extremamente legível e pronto para formatação segundo convenções ABNT.\n"
                    "Use '# Título', '## SEÇÕES NUMERADAS', '### Subseções', listas e negrito.\n"
                    "Inclua, quando sustentados pela fonte: objetivo, escopo, pré-requisitos, "
                    "procedimento passo a passo, pontos de atenção, validação e referências.\n"
                    "REGRA CRÍTICA: a TRANSCRIÇÃO ORIGINAL abaixo é a única fonte factual. "
                    "Não amplie escopo, frequência, obrigatoriedade, público, risco, norma ou "
                    "procedimento. Não inclua afirmações genéricas de conformidade.\n"
                    "As NOTAS EDITORIAIS servem apenas para organização e nunca superam a fonte.\n"
                    "Marque qualquer lacuna indispensável como [VALIDAR], sem preenchê-la.\n"
                    "Não use blocos de código ou JSON. Entregue somente o documento.\n"
                    f"TÍTULO DEFINIDO PELO USUÁRIO: {request.title or '[não informado]'}\n"
                    "Se houver título definido, reproduza-o exatamente no título do manual. "
                    "Se não houver, crie um título curto sustentado pelo tema da fonte, sem [VALIDAR].\n\n"
                    f"TRANSCRIÇÃO ORIGINAL:\n{source_context}\n\n"
                    f"NOTAS EDITORIAIS:\n{current_context}"
                )
                
                markdown_text = await run_adhoc_agent("WriterAgent", "Você é um redator técnico experiente.", markdown_prompt)

                yield f'event: progress\ndata: {{"stage": "JSON_CONVERTER", "progress": 87, "log": "Auditando fidelidade factual..."}}\n\n'
                audit_prompt = (
                    "Compare o RASCUNHO com a TRANSCRIÇÃO ORIGINAL e devolva o documento corrigido.\n"
                    "Remova toda afirmação, exemplo, adjetivo, frequência, urgência, escopo, "
                    "obrigação, norma ou procedimento que não esteja sustentado pela transcrição.\n"
                    "Não transforme sugestões em fatos. Campos [VALIDAR] podem indicar somente "
                    "o dado ausente, sem exemplos de possíveis respostas.\n"
                    "Preserve a estrutura Markdown e responda apenas com o manual corrigido.\n\n"
                    f"TRANSCRIÇÃO ORIGINAL:\n{source_context}\n\n"
                    f"RASCUNHO:\n{markdown_text}"
                )
                markdown_text = await run_adhoc_agent(
                    "FactualAuditor",
                    "Você é um auditor factual conservador. Na dúvida, remova ou marque [VALIDAR].",
                    audit_prompt,
                )
                markdown_content_for_ui = markdown_text
                
                # Generate DOCX from Markdown
                yield f'event: progress\ndata: {{"stage": "WRITER", "progress": 90, "log": "Formatando documento padrão..."}}\n\n'
                
                filename = f"manual_{request.doc_id}.docx"
                filepath = os.path.join(MANUALS_DIR, filename)
                build_docx_from_markdown(markdown_text, filepath)
                manual_docx_path = f"/data/saida/docx/{filename}"

            yield f'event: progress\ndata: {{"stage": "WRITER", "progress": 100, "log": "Concluído."}}\n\n'

            # Send Content to UI
            # Use json.dumps for safe string escaping in JSON payload
            yield f'event: complete\ndata: {json.dumps({"manual_content": markdown_content_for_ui, "manual_docx_path": manual_docx_path, "manual_pdf_path": "/placeholder.pdf", "transcript_path": transcript_path})}\n\n'

        except Exception as e:
            import traceback
            traceback.print_exc()
            message = str(e)
            if "429" in message or "RESOURCE_EXHAUSTED" in message:
                message = "Limite diário da API Google atingido. Tente novamente mais tarde ou use o provedor local."
            yield f'event: error\ndata: {json.dumps({"message": message})}\n\n'

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/manual/{doc_id}")
def get_manual(doc_id: str):
    if doc_id in manuals_db:
        return manuals_db[doc_id]
    return {"doc_id": doc_id, "content": "Conteúdo não encontrado.", "updated_at": "now"}

@app.put("/manual/{doc_id}")
async def update_manual(doc_id: str, update: ManualUpdate):
    manuals_db[doc_id] = {
        "doc_id": doc_id,
        "content": update.content,
        "updated_at": "now"
    }
    return manuals_db[doc_id]

@app.get("/events/{user_id}")
async def sse_endpoint(user_id: str, is_audio: str = "false"):
    print(f"Client #{user_id} connected via SSE")
    async def event_generator():
        try:
            yield f'data: {json.dumps({"type": "connection", "status": "connected", "user_id": user_id})}\n\n'
            while True:
                await asyncio.sleep(15)
                yield ": keep-alive\n\n"
        except asyncio.CancelledError:
            print(f"Client #{user_id} disconnected")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
        }
    )

@app.post("/convert/docx")
async def convert_to_docx(update: ManualUpdate):
    try:
        # Always use the standard formatting builder for edits for now
        # (Simplifies logic: if user edits Markdown, they get a standard styled DOCX)
        
        filename = f"manual_editado_{os.urandom(4).hex()}.docx"
        filepath = os.path.join(OUTPUT_DIR, "docx", filename)
        
        build_docx_from_markdown(update.content, filepath)
        
        return FileResponse(filepath, media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document', filename=filename)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("app.server:app", host="127.0.0.1", port=int(os.getenv("AIDO_PORT", "8000")), reload=False)
