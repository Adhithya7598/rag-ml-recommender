document.addEventListener('DOMContentLoaded', () => {
    const queryInput = document.getElementById('queryInput');
    const fileInput = document.getElementById('fileInput');
    const dropZone = document.getElementById('dropZone');
    const fileLabel = document.getElementById('fileLabel');
    const recommendBtn = document.getElementById('recommendBtn');
    
    const resultContainer = document.getElementById('resultContainer');
    
    const directContent = document.getElementById('directContent');
    const ragContent = document.getElementById('ragContent');
    
    const directPulse = document.getElementById('directPulse');
    const ragPulse = document.getElementById('ragPulse');
    
    const btnLoader = document.getElementById('btnLoader');
    const btnText = recommendBtn.querySelector('span');
    const errorBox = document.getElementById('errorBox');

    let selectedFile = null;

    const SKELETON_HTML = `
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
        <div class="skeleton-line"></div>
        <div class="skeleton-line short"></div>
    `;

    // File Selection
    dropZone.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            selectedFile = e.target.files[0];
            fileLabel.textContent = `Selected: ${selectedFile.name}`;
            dropZone.style.borderColor = 'var(--primary)';
        }
    });

    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            selectedFile = e.dataTransfer.files[0];
            fileLabel.textContent = `Selected: ${selectedFile.name}`;
            dropZone.style.borderColor = 'var(--primary)';
        }
    });

    function renderMarkdown(text) {
        if (window.marked && window.marked.parse) {
            return window.marked.parse(text);
        }
        // Simple fallback parser
        return text
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/### (.*?)(?:<br>|$)/g, '<h3>$1</h3>')
            .replace(/- (.*?)(?:<br>|$)/g, '<li>$1</li>');
    }

    async function streamRecommendation(endpoint, payload, contentElement, pulseElement) {
        // Show pulse indicator and set initial empty state
        pulseElement.style.display = 'inline-block';
        contentElement.innerHTML = SKELETON_HTML;

        try {
            let response;
            if (selectedFile) {
                const formData = new FormData();
                formData.append('file', selectedFile);
                response = await fetch(`http://127.0.0.1:8000/upload/${endpoint}`, {
                    method: 'POST',
                    body: formData
                });
            } else {
                response = await fetch(`http://127.0.0.1:8000/recommend/${endpoint}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
            }

            if (!response.ok) {
                throw new Error(`Failed to fetch from ${endpoint}`);
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let accumulatedMarkdown = "";
            let clearedSkeleton = false;
            let buffer = "";

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop(); // Keep the last incomplete line in buffer

                for (const line of lines) {
                    const trimmedLine = line.trim();
                    if (trimmedLine.startsWith('data: ')) {
                        try {
                            const parsed = JSON.parse(trimmedLine.substring(6));
                            if (parsed.error) {
                                throw new Error(parsed.error);
                            }
                            if (parsed.text) {
                                if (!clearedSkeleton) {
                                    contentElement.innerHTML = "";
                                    clearedSkeleton = true;
                                }
                                accumulatedMarkdown += parsed.text;
                                contentElement.innerHTML = renderMarkdown(accumulatedMarkdown);
                            }
                        } catch (err) {
                            console.error("JSON parsing error", err);
                        }
                    }
                }
            }

            // Flush remaining buffer just in case
            if (buffer.trim().startsWith('data: ')) {
                try {
                    const parsed = JSON.parse(buffer.trim().substring(6));
                    if (parsed.text) {
                        if (!clearedSkeleton) {
                            contentElement.innerHTML = "";
                            clearedSkeleton = true;
                        }
                        accumulatedMarkdown += parsed.text;
                        contentElement.innerHTML = renderMarkdown(accumulatedMarkdown);
                    }
                } catch(e) {}
            }

        } catch (error) {
            console.error(error);
            contentElement.innerHTML = `
                <div class="error-box" style="margin-top: 0;">
                    <p>⚠️ Error: ${error.message || "Failed to retrieve recommendation."}</p>
                </div>
            `;
        } finally {
            pulseElement.style.display = 'none';
        }
    }

    recommendBtn.addEventListener('click', async () => {
        const query = queryInput.value.trim();
        
        if (!query && !selectedFile) {
            alert("Please provide a description or upload a dataset.");
            return;
        }

        // Reset and show container
        errorBox.style.display = 'none';
        recommendBtn.disabled = true;
        btnLoader.style.display = 'block';
        btnText.style.opacity = '0.5';
        
        resultContainer.style.display = 'block';
        resultContainer.scrollIntoView({ behavior: 'smooth' });

        const payload = { query };

        // Start both streaming recommendations in parallel
        await Promise.allSettled([
            streamRecommendation('direct', payload, directContent, directPulse),
            streamRecommendation('rag', payload, ragContent, ragPulse)
        ]);

        // Restore button state once both are complete
        recommendBtn.disabled = false;
        btnLoader.style.display = 'none';
        btnText.style.opacity = '1';
    });

    // Handle Enter key for submission
    queryInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            recommendBtn.click();
        }
    });
});
