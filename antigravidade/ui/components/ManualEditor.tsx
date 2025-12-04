import React from 'react';
import { AidoDocument, ManualDraft, SystemStatus } from '../types';
import ReactMarkdown from 'react-markdown';

interface ManualEditorProps {
  document: AidoDocument;
  draft?: ManualDraft;
  onDownloadTxt: () => void;
  onDownloadDocx: () => void;
  onDownloadPdf: () => void;
  systemStatus: SystemStatus;
}

const ManualEditor: React.FC<ManualEditorProps> = ({
  document,
  draft,
  onDownloadDocx,
  systemStatus,
}) => {
  if (!document) return null;

  const editorValue = draft?.content ?? document.manualContent ?? document.content ?? '';
  
  const friendlyDate = draft?.updatedAt
    ? new Date(draft.updatedAt).toLocaleString()
    : document.manualDocxPath
    ? 'Sincronizado com pipeline'
    : 'Nunca salvo';
    
  const statusEntries = [
    { label: 'ADK', value: systemStatus.adk },
    { label: 'Whisper', value: systemStatus.whisper },
    { label: 'Postgres', value: systemStatus.postgres },
  ];

  return (
    <div className="flex-1 flex flex-col bg-[#E8F1F9] relative h-full overflow-hidden">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4 flex items-center justify-between shadow-sm z-20 flex-shrink-0">
        <div>
          <p className="text-[10px] font-mono uppercase tracking-[0.3em] text-[#005691] mb-1">Visualizador de Manual</p>
          <h1 className="text-xl font-bold text-[#1C1C1C] font-sans">{document.name}</h1>
          <div className="flex items-center gap-3 mt-2">
            <span className="text-[10px] text-gray-400">Última atualização: {friendlyDate}</span>
            <div className="h-3 w-[1px] bg-gray-200"></div>
            <div className="flex gap-2">
              {statusEntries.map((entry) => (
                <span
                  key={entry.label}
                  className={`text-[9px] font-bold uppercase tracking-wider ${entry.value === 'active' ? 'text-[#4c7c13]' : 'text-gray-400'}`}
                >
                  {entry.label} ●
                </span>
              ))}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={onDownloadDocx}
            className="px-6 py-2.5 text-xs font-bold text-white bg-[#005691] hover:bg-[#004a7c] transition-colors rounded-sm shadow-sm flex items-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg>
            Download DOCX
          </button>
        </div>
      </div>

      {/* Document Canvas - ABNT Style */}
      <div className="flex-1 overflow-y-auto p-8 custom-scrollbar flex justify-center bg-[#E8F1F9]">
        {/* A4 Paper Container */}
        <div 
          className="bg-white shadow-lg flex flex-col relative shrink-0" // Added shrink-0 to prevent shrinking
          style={{
            width: '210mm', // A4 width
            minHeight: '297mm', // A4 height
            height: 'fit-content', // Use fit-content to grow with text
            paddingTop: '30mm', // 3cm top
            paddingBottom: '20mm', // 2cm bottom
            paddingLeft: '30mm', // 3cm left
            paddingRight: '20mm', // 2cm right
            boxSizing: 'border-box'
          }}
        >
          {/* Bosch Header Stripe (Blue) - Absolute to not affect flow */}
          <div className="absolute top-0 left-0 right-0 h-2 bg-gradient-to-r from-[#005691] via-[#008ECF] to-[#005691]"></div>
          
          {/* Content Area with Strict Formatting */}
          <div 
            className="flex-1 w-full text-[#1C1C1C] outline-none prose max-w-none prose-p:text-justify prose-headings:text-left"
            style={{ 
              fontFamily: '"Bosch Office Sans", Inter, "Helvetica Neue", Helvetica, Arial, sans-serif', // Prioritize Bosch Office Sans
              fontSize: '12pt',
              lineHeight: '1.5',
              textAlign: 'justify',
              overflowWrap: 'break-word',
              wordWrap: 'break-word'
            }} 
          >
            <ReactMarkdown
              components={{
                h1: ({node, ...props}) => <h1 style={{fontSize: '16pt', fontWeight: 'bold', marginTop: '0', marginBottom: '24pt', textAlign: 'left', textTransform: 'none'}} {...props} />,
                h2: ({node, ...props}) => <h2 style={{fontSize: '14pt', fontWeight: 'bold', marginTop: '18pt', marginBottom: '12pt'}} {...props} />,
                h3: ({node, ...props}) => <h3 style={{fontSize: '12pt', fontWeight: 'bold', marginTop: '12pt', marginBottom: '6pt'}} {...props} />,
                p: ({node, ...props}) => <p style={{marginBottom: '12pt', textIndent: '0'}} {...props} />, // Removed aggressive textIndent for modern look, or reduce to '1em' if desired. Let's try 0 for cleaner block look common in business docs.
                ul: ({node, ...props}) => <ul style={{marginBottom: '12pt', paddingLeft: '1.5em', listStyleType: 'disc'}} {...props} />, // Standardized padding (approx 0.5cm)
                ol: ({node, ...props}) => <ol style={{marginBottom: '12pt', paddingLeft: '1.5em', listStyleType: 'decimal'}} {...props} />, // Standardized padding
                li: ({node, ...props}) => <li style={{marginBottom: '6pt', paddingLeft: '0.2em'}} {...props} />, // Minimal padding for item itself
                code: ({node, ...props}) => <code style={{backgroundColor: '#F7F9FB', border: '1px solid #E5E7EB', padding: '0.2em 0.4em', borderRadius: '3px', fontFamily: '"JetBrains Mono", monospace', fontSize: '0.9em'}} {...props} />,
                pre: ({node, ...props}) => <pre style={{backgroundColor: '#F7F9FB', border: '1px solid #E5E7EB', padding: '1em', borderRadius: '5px', overflowX: 'auto', marginBottom: '12pt', fontFamily: '"JetBrains Mono", monospace', fontSize: '0.9em'}} {...props} />,
                blockquote: ({node, ...props}) => <blockquote style={{borderLeft: '4px solid #005691', paddingLeft: '1em', color: '#1C1C1C', fontStyle: 'italic', marginBottom: '12pt', backgroundColor: '#F9FBFC', borderBottomRightRadius: '3px', borderTopRightRadius: '3px'}} {...props} />,
              }}
            >
              {editorValue}
            </ReactMarkdown>
          </div>
          
          {/* Page Footer */}
          <div className="mt-auto pt-8 border-t border-gray-100 flex items-center justify-between text-[10pt] text-gray-400 font-sans">
            <span>Bosch Internal | {document.name}</span>
            <span>Aido Generated</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ManualEditor;
