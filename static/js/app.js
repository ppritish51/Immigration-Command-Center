document.addEventListener('DOMContentLoaded', () => {
    fetchCases();
    setupModal();
});

// Determine pure CSS classes based on textual status
function getStatusClass(title) {
    const t = title.toLowerCase();
    if (t.includes('error') || t.includes('not receive') || t.includes('returned') || t.includes('destroyed') || t.includes('revoke')) return 'status-error';
    if (t.includes('approved') || t.includes('mailed') || t.includes('delivered')) return 'status-approved';
    return 'status-pending';
}

async function fetchCases() {
    try {
        const res = await fetch('/api/cases');
        const data = await res.json();
        const tbody = document.getElementById('casesBody');
        tbody.innerHTML = '';

        data.cases.forEach(c => {
            const tr = document.createElement('tr');

            // Build Button HTML
            let actionHtml = '';
            if (c.action.active) {
                actionHtml = `<button class="btn btn-primary" onclick="openAr11Modal('${c.receipt_number}')">${c.action.label}</button>`;
            } else {
                actionHtml = `
                <div class="tooltip-container">
                    <button class="btn btn-disabled">${c.action.label}</button>
                    <span class="tooltip">${c.action.tooltip}</span>
                </div>`;
            }

            tr.innerHTML = `
                <td>
                    <div class="receipt-no">${c.receipt_number}</div>
                    <div class="form-type">${c.form_type}</div>
                </td>
                <td>
                    <span class="status-badge ${getStatusClass(c.status_title)}">${c.status_title}</span>
                </td>
                <td style="color: var(--text-secondary); font-size: 0.85rem; max-width: 300px;">
                    ${c.status_desc.substring(0, 100)}${c.status_desc.length > 100 ? '...' : ''}
                </td>
                <td style="text-align: right;">
                    ${actionHtml}
                </td>
            `;
            tbody.appendChild(tr);
        });

    } catch (e) {
        document.getElementById('casesBody').innerHTML = `<tr><td colspan="4" style="color: red; text-align:center;">Error fetching cases: ${e}</td></tr>`;
    }
}

async function trackNewCase() {
    const input = document.getElementById('newReceiptInput');
    const receipt = input.value.trim();

    if (!receipt) {
        alert("Please enter a receipt number.");
        return;
    }

    // Show Modal Loading State
    const modal = document.getElementById('addCaseModal');
    document.getElementById('addCaseReceiptLoading').innerText = receipt;
    document.getElementById('addCaseLoading').style.display = 'block';
    document.getElementById('addCaseResult').style.display = 'none';
    document.getElementById('addCaseFooter').style.display = 'none';
    modal.classList.add('active');

    try {
        const res = await fetch('/api/cases/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ receipt_number: receipt })
        });

        const data = await res.json();

        if (data.error) {
            alert(data.error);
            modal.classList.remove('active');
            return;
        }

        // Show Modal Result State
        document.getElementById('addCaseLoading').style.display = 'none';
        document.getElementById('addCaseResult').style.display = 'block';
        document.getElementById('addCaseFooter').style.display = 'flex';

        const caseData = data.case;
        document.getElementById('addCaseReceiptResult').innerText = caseData.receipt_number;
        const badge = document.getElementById('addCaseStatusBadge');
        badge.className = `status-badge ${getStatusClass(caseData.status_title)}`;
        badge.innerText = caseData.status_title;
        document.getElementById('addCaseDescResult').innerHTML = caseData.status_desc;

        input.value = '';

    } catch (e) {
        alert("Error tracking case: " + e.message);
        modal.classList.remove('active');
    }
}

// Modal Logic
function openAr11Modal(receiptNumber) {
    document.getElementById('modalReceiptDisplay').innerText = receiptNumber;
    document.getElementById('modalReceiptInput').value = receiptNumber;

    // Reset state
    document.getElementById('modalSetup').style.display = 'block';
    document.getElementById('modalExecution').style.display = 'none';
    document.getElementById('modalFooter').style.display = 'flex';
    document.getElementById('terminal').innerHTML = '';
    document.getElementById('terminal').style.display = 'none';
    document.getElementById('agentStreamContainer').style.display = 'none';
    document.getElementById('agentStreamFrame').src = '';

    // Show Modal
    document.getElementById('ar11Modal').classList.add('active');
}

function setupModal() {
    // AR-11 Modal
    document.getElementById('closeModal').addEventListener('click', closeModal);
    document.getElementById('cancelModal').addEventListener('click', closeModal);
    document.getElementById('deployAgentBtn').addEventListener('click', startAgentStream);

    // Add Case Modal
    document.getElementById('closeAddCaseModal').addEventListener('click', closeAddCaseModal);
    document.getElementById('cancelAddCaseModal').addEventListener('click', closeAddCaseModal);
    document.getElementById('confirmAddCaseBtn').addEventListener('click', async () => {
        closeAddCaseModal();
        await fetchCases(); // Reload the table
    });
}

function closeModal() {
    document.getElementById('ar11Modal').classList.remove('active');
}

function closeAddCaseModal() {
    document.getElementById('addCaseModal').classList.remove('active');
}

function appendToTerminal(message) {
    const terminal = document.getElementById('terminal');
    terminal.style.display = 'block';
    const line = document.createElement('div');
    line.className = 'terminal-line';

    const time = new Date().toLocaleTimeString('en-US', { hour12: false, hour: 'numeric', minute: '2-digit', second: '2-digit' });
    line.innerHTML = `<span class="terminal-status">[${time}]</span> ${message}`;
    terminal.appendChild(line);
    terminal.scrollTop = terminal.scrollHeight;
}

async function startAgentStream() {
    // Switch UI to execution mode
    document.getElementById('modalSetup').style.display = 'none';
    document.getElementById('modalExecution').style.display = 'block';
    document.getElementById('modalFooter').style.display = 'none';

    const receipt = document.getElementById('modalReceiptInput').value;
    const oldAddr = encodeURIComponent(document.getElementById('oldAddress').value);
    const newAddr = encodeURIComponent(document.getElementById('newAddress').value);

    appendToTerminal("Initializing agent deployment vector...");

    try {
        // We use EventSource wrapper around the GET streaming endpoint
        // For POST SSE, fetch API stream reader is better
        const url = `/api/action/ar11/stream?receipt=${receipt}&old_addr=${oldAddr}&new_addr=${newAddr}`;

        const response = await fetch(url, { method: 'GET' });
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");

        while (true) {
            const { done, value } = await reader.read();
            if (done) {
                appendToTerminal("✅ Execution Complete. Connection Closed.");
                break;
            }
            const chunk = decoder.decode(value, { stream: true });
            // Standard SSE splits by \n\n
            const events = chunk.split('\n\n');
            events.forEach(event => {
                if (event.startsWith('data: ')) {
                    const dataStr = event.substring(6);
                    try {
                        const parsed = JSON.parse(dataStr);
                        if (parsed.type === "PROGRESS") {
                            // Extract the text content from the progress event if it's there
                            const purpose = parsed.purpose || parsed.status || "Executing step...";
                            appendToTerminal(`> [PROGRESS] ${purpose}`);
                        } else if (parsed.type === "HEARTBEAT") {
                            // Optional: show soft heartbeat or ignore
                            // appendToTerminal(`> [Heartbeat] Keep-alive received.`);
                        } else if (parsed.type === "STREAMING_URL") {
                            appendToTerminal(`> [STREAM] Connecting to agent video stream...`);
                            if (parsed.streamingUrl) {
                                document.getElementById('agentStreamContainer').style.display = 'block';
                                document.getElementById('agentStreamFrame').src = parsed.streamingUrl;
                            }
                        } else if (parsed.type === "RESULT") {
                            appendToTerminal(`> [RESULT]: ${JSON.stringify(parsed)}`);
                        } else if (parsed.status) {
                            appendToTerminal(`> ${parsed.status}`);
                        } else if (parsed.result) {
                            appendToTerminal(`> [RESULT]: ${JSON.stringify(parsed.result)}`);
                            if (parsed.screenshot_url) {
                                appendToTerminal(`> Screenshot captured: <a href="${parsed.screenshot_url}" target="_blank" style="color:cyan;">[View]</a>`);
                            }
                        } else if (parsed.error) {
                            appendToTerminal(`[ERROR]: ${parsed.error}`);
                            line.style.color = '#ef4444';
                        } else {
                            // Catch all for debugging
                            appendToTerminal(`> [API]: ${dataStr}`);
                        }
                    } catch (e) {
                        // raw or unparseable event
                        if (dataStr.trim().length > 0) {
                            appendToTerminal(`> ${dataStr}`);
                        }
                    }
                }
            });
        }
    } catch (e) {
        appendToTerminal(`[FATAL ERROR]: ${e}`);
    }

    // Once done, let user close
    setTimeout(() => {
        document.getElementById('modalFooter').style.display = 'flex';
        document.getElementById('cancelModal').innerText = "Close Window";
        document.getElementById('deployAgentBtn').style.display = 'none';
    }, 1000);
}
