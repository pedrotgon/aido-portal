# Project Poster: Aido - Support for Documentation Automation

---

### How does this project fit with the strategy?
The Aido project supports the **WINGS** strategic plan and the goal of applying **artificial intelligence in our processes**. Our idea is to use AI to help us create technical manuals, aiming to simplify a task that is currently manual and time-consuming.

*Link to strategy page: [Link to internal strategy page]*

---
	
### Team
*   **Project Owner:** FIXED-TERM Goncalves Pedro (GS/OBR12-LA1)
*   **Team Members:** Souza Thayse (GS/OBR1-LA1); Moraes Lilian (GS/OBR12-LA1); Freire Karen (GS/OBR12-LA1); De Castro Teixeira Gabriela (GS/OBR12-LA1); Fochezatto Henrique (GS/OBR13-LA1); Andrade Bruna (GS/OBR12-LA1); Aquino Natalia (GS/OBR12-LA1); Espildora Santolaia Juliet (GS/OBR12-LA1); Fernandes Luam (GS/OBR12-LA1); Mercatelli Lais (GS/OBR12-LA1); Oliveira Nayara (GS/OBR12-LA1); Rocha Sofia (GS/OBR12-LA1); Monteiro Julia (GS/OBR1-LA1); FIXED-TERM Silvestre Gabriel (GS/OBR12-LA1)

---
	
### Status
 

---

### Problem Context

*   **Why are we doing this?**
    *   **The problem:** The current process relies on individuals watching a video and writing a manual based on their **personal interpretation**. This method is not only slow, but it also leads to **inconsistent and subjective documentation**, where important details can be missed or misinterpreted depending on the author.
    *   **Impact of the problem:** This results in unreliable and inconsistent documentation, creating risks in process execution and making it difficult to maintain a single source of truth for technical knowledge.

*   **How do we measure success?**
    *   We would like to reduce the time needed to create a draft manual.
    *   We hope to reduce the **time and energy** spent on this task.
    *   We want the generated manuals to be useful and well-received by the teams.
    *   The goal is for the platform to help generate a good volume of documents.

*   **What are the possible solutions?**
    1.  **Keep the Manual Interpretation Process:** An employee watches the video, interprets the content, and writes a manual from their own notes and understanding. This process is highly **subjective**, and the quality of the manual depends entirely on the individual author.
    2.  **Use Existing Internal (Text-Only) AI:** An employee would still have to watch the video and write a **subjective summary**. They could then paste this summary into the internal AI. This **does not solve the core problem of subjectivity and information loss**, as the AI never accesses the original source material.
    3.  **Proposed Solution (Aido):** Aido works directly from the **original source of truth** (the media file). It performs a complete and **objective transcription** and then uses AI to structure that complete information. This ensures that critical details are not lost due to subjective human interpretation.

---

### Validation

*   **What do we already know?**
    *   We know that many training sessions and workshops are recorded and that the current documentation process consumes a lot of our colleagues' time.
    *   *Link to details: [Link to cost/time analysis of the current process]*

*   **What do we need to find out?**
    *   Is the quality of the AI-generated text good enough to be a useful starting point?
    *   How much review and adjustment work will be needed after the tool does its part?
    *   Is the tool easy and friendly for everyone to use?
    *   How does the AI handle the different accents, noises, and technical terms we use?

---

### Getting it Done

*   **What are we doing?**
    *   **Summary:** **Aido** is a flexible tool that aims to help with document creation. It can start from various sources: from simple **text instructions**, an existing **.docx document**, or an **audio/video** file. The user can even combine these inputs to guide the creation of the manual, which the tool delivers as a draft ready for review.

*   **Why will a colleague want to use this?**
    *   We hope our colleagues will find Aido useful for **making the task of documenting** their work easier. The intention is to help save time and effort, allowing knowledge to be recorded and shared in a simpler, more collaborative way.
    *   *Link to details: [Link to an internal post or announcement]*

*   **What does the solution look like?**
    *   The solution is a simple web application where a user can upload a file, track the process, and, at the end, receive the generated document to review and download.
    *   *Link to details: [Link to the prototype in Figma or sketches]*

*   **Scale and scope**
    *   **Initial Scope:** To get the process working well for one file at a time, using a standard document template.
    *   **Out of Initial Scope:** Handling multiple files at once, complex integrations with other platforms, etc.
    *   **Effort Estimate:** M (Medium)
    *   *Link to details: [Link to the architecture documentation]*

---
*Learn more: https://www.atlassian.com/team-playbook/plays/project-poster*

---
---

## Appendix: End-to-End User Walkthrough

This walkthrough demonstrates a complete execution using multiple inputs to guide the AI: a video file for transcription, a custom `.docx` template for structure, and specific text instructions.

### Step 1: Initial Screen
The user accesses the Aido main page. The interface is clean, showing the main options to start a new document.

`[SCREENSHOT_OF_MAIN_PAGE_HERE]`

### Step 2: File Upload
The user uploads the primary media file (`video_procedimento.mp4`) and also selects a custom `.docx` template (`template_manuais_v2.docx`) to define the final document's structure.

`[SCREENSHOT_OF_FILE_UPLOAD_AREA_HERE]`

### Step 3: Adding Instructions
In the text area, the user adds specific instructions to guide the AI, such as "Focus on the safety procedures mentioned in the first half of the video and add a specific chapter for maintenance."

`[SCREENSHOT_OF_TEXT_INSTRUCTIONS_FIELD_HERE]`

### Step 4: Pipeline Execution
After clicking "Generate," the user sees a real-time progress screen. The UI shows each stage of the AI pipeline (Transcription, Structuring, Mastering, Writer) as it completes, providing transparency.

`[SCREENSHOT_OF_PIPELINE_IN_PROGRESS_HERE]`

### Step 5: Reviewing the Result
Once finished, the application displays the AI-generated manual content in a text editor on the left. The AI has successfully transcribed the video, structured the content based on the `.docx` template, and incorporated the user's specific text instructions.

`[SCREENSHOT_OF_FINAL_REVIEW_SCREEN_HERE]`

### Step 6: Downloading the Final Document
On the right, download links are available. The user downloads the final, formatted `manual_final.docx`, which is ready for final review and distribution.

`[SCREENSHOT_OF_DOWNLOAD_LINKS_HERE]`
