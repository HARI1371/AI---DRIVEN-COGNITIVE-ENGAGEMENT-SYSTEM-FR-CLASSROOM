document.getElementById("captureForm").addEventListener("submit", function(e) {
    e.preventDefault();

    let status = document.getElementById("status");
    let submitBtn = this.querySelector("button");

    // 1. Visual Feedback: Disable button and start "Scanning" mode
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-sync fa-spin"></i> INITIALIZING SENSORS...';
    
    status.style.color = "var(--neon-cyan)";
    status.innerHTML = `
        <div class="animate__animated animate__pulse animate__infinite">
            📸 SCANNING BIOMETRICS... PLEASE HOLD STILL
        </div>
    `;

    let formData = new FormData(this);

    fetch("/start_capture", {
        method: "POST",
        body: formData
    })
    .then(res => res.text())
    .then(data => {
        // 2. Success Feedback: Pro-level SweetAlert2 Popup
        Swal.fire({
            title: 'DATA ENROLLED',
            text: data,
            icon: 'success',
            background: '#0a0a0a',
            color: '#00f2ff',
            confirmButtonColor: '#0062ff',
            showClass: { popup: 'animate__animated animate__flipInX' }
        });

        // Reset UI
        status.innerHTML = "✅ SYSTEM READY";
        submitBtn.disabled = false;
        submitBtn.innerHTML = "RE-SCAN BIOMETRICS";
    })
    .catch(err => {
        // 3. Error Feedback: Tactical Red Alert
        status.style.color = "#ff0000";
        status.innerHTML = "❌ SYSTEM BREACH: CAPTURE FAILED";
        
        Swal.fire({
            title: 'ENCRYPTION ERROR',
            text: 'Could not communicate with the AI Module.',
            icon: 'error',
            background: '#0a0a0a',
            color: '#ff0000',
            confirmButtonColor: '#ff0000'
        });

        submitBtn.disabled = false;
        submitBtn.innerHTML = "RETRY INITIALIZATION";
    });
});