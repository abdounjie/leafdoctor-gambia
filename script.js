
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("upload-form");
  const fileInput = document.getElementById("imageUpload");
  const diagnosisText = document.getElementById("diagnosis-text");
  const symptomInput = document.getElementById("symptomText");
  const voiceBtn = document.getElementById("voiceInput");

  const API_URL = "https://your-api-url.onrender.com/analyze"; // Replace with your actual Flask API URL

  // 🎤 Voice Input Feature
  if ("webkitSpeechRecognition" in window && voiceBtn) {
    const recognition = new webkitSpeechRecognition();
    recognition.lang = "en-US";

    voiceBtn.addEventListener("click", () => {
      recognition.start();
      diagnosisText.textContent = "🎙️ Listening... Please describe the leaf issue.";
    });

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      symptomInput.value = transcript;
      diagnosisText.textContent = "✅ Voice input received. You can now analyze.";
    };

    recognition.onerror = () => {
      diagnosisText.textContent = "⚠️ Voice input error. Try again or type manually.";
    };
  } else if (voiceBtn) {
    voiceBtn.disabled = true;
    voiceBtn.textContent = "🎤 Not supported";
  }

  // 📤 Form Submission: Image + Text
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const formData = new FormData();
    const file = fileInput.files[0];
    const symptomText = symptomInput.value.trim();

    if (!file && !symptomText) {
      diagnosisText.textContent = "📎 Please upload a leaf image or describe symptoms.";
      return;
    }

    if (file) {
      formData.append("image", file);
    }

    if (symptomText) {
      formData.append("symptomText", symptomText);
    }

    diagnosisText.textContent = "🔍 Analyzing... Please wait.";

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Server error");
      }

      const data = await response.json();
      diagnosisText.textContent =
        data.result || "No diagnosis provided. Try again with a different leaf or description.";
    } catch (error) {
      console.error("Error:", error);
      diagnosisText.textContent =
        "🚫 Something went wrong. Check your connection or try again later.";
    }
  });
});
