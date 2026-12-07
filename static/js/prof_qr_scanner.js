
document.addEventListener("DOMContentLoaded", function () {

    const reader = document.getElementById("reader");
    const scanMessage = document.getElementById("scanMessage");
    const scanResult = document.getElementById("scanResult");
    const presentCount = document.getElementById("presentCount");
    const endAttendanceForm = document.getElementById("endAttendanceForm");

    const classId = reader.dataset.classId;

    let isProcessing = false;

    function showMessage(message, type) {

        scanMessage.textContent = message;
        scanMessage.className = "scan-message";

        if (type) {
            scanMessage.classList.add(type);
        }
    }

    function showResult(name, studentId, message, success) {

        scanResult.innerHTML = "";

        const details = document.createElement("div");
        details.className = "scan-result-details";

        const heading = document.createElement("h3");
        heading.textContent = name || "Unknown Student";

        const id = document.createElement("p");
        id.textContent = "Student ID: " + (studentId || "Unavailable");

        const status = document.createElement("span");
        status.className = "result-status";

        if (!success) {
            status.classList.add("error");
        }

        status.textContent = message;

        details.appendChild(heading);
        details.appendChild(id);
        details.appendChild(status);

        scanResult.appendChild(details);
    }

    async function processQRCode(decodedText) {

        if (isProcessing) {
            return;
        }

        isProcessing = true;

        showMessage("Checking student QR code...", "");

        try {

            const response = await fetch("/prof-scan-qr", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    qr_token: decodedText,
                    class_id: classId
                })
            });

            const result = await response.json();

            if (result.success) {

                showMessage(result.message, "success");

                showResult(
                    result.student_name,
                    result.student_id,
                    "Attendance Recorded",
                    true
                );

                const currentCount = Number(presentCount.textContent);
                presentCount.textContent = currentCount + 1;

            } else {

                showMessage(result.message, "error");

                showResult(
                    result.student_name || "Scan Not Accepted",
                    result.student_id,
                    result.message,
                    false
                );

            }

        } catch (error) {

            showMessage(
                "Unable to connect to the server. Please try again.",
                "error"
            );

        }

        setTimeout(function () {
            isProcessing = false;
        }, 1500);
    }

    if (endAttendanceForm) {

        endAttendanceForm.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to end this attendance session? Students will no longer be able to scan their QR codes for this session."
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    }

    if (typeof Html5QrcodeScanner === "undefined") {

        showMessage(
            "QR scanner library could not load. Check your internet connection.",
            "error"
        );

        return;
    }

    const scanner = new Html5QrcodeScanner(
        "reader",
        {
            fps: 10,
            qrbox: {
                width: 220,
                height: 220
            },
            aspectRatio: 1
        },
        false
    );

    scanner.render(
        function (decodedText) {
            processQRCode(decodedText);
        },
        function () {
            // Ignore frames where no QR code is detected.
        }
    );

});
