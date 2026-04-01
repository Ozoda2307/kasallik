const menuBtn = document.getElementById("menuBtn");
const navLinks = document.getElementById("navLinks");
const symptomFile = document.getElementById("symptomFile");
const imagePreviewBox = document.getElementById("imagePreviewBox");
const filePreviewBox = document.getElementById("filePreviewBox");
const resultBox = document.getElementById("resultBox");

if (menuBtn && navLinks) {
  menuBtn.addEventListener("click", () => {
    navLinks.classList.toggle("show");
  });
}

if (symptomFile) {
  symptomFile.addEventListener("change", function () {
    imagePreviewBox.innerHTML = "";
    filePreviewBox.innerHTML = "";

    const file = this.files[0];
    if (!file) return;

    if (file.type.startsWith("image/")) {
      const img = document.createElement("img");
      img.src = URL.createObjectURL(file);
      img.alt = "Preview";
      img.style.maxWidth = "220px";
      img.style.borderRadius = "12px";
      img.style.marginTop = "10px";
      img.style.boxShadow = "0 8px 20px rgba(0,0,0,0.08)";
      imagePreviewBox.appendChild(img);
    } else {
      filePreviewBox.innerHTML = `
        <div style="
          margin-top:10px;
          padding:12px 14px;
          background:#f4f7fb;
          border-radius:10px;
          color:#2b3a55;
          font-weight:600;
        ">
          Yuklangan fayl: ${file.name}
        </div>
      `;
    }
  });
}

async function checkSymptoms() {
  const symptoms = document.getElementById("symptoms")?.value.trim();
  const age = document.getElementById("ageInput")?.value.trim();
  const duration = document.getElementById("durationInput")?.value;
  const file = document.getElementById("symptomFile")?.files[0];

  if (!symptoms) {
    resultBox.innerHTML = `
      <div style="color:#c62828;font-weight:600;">
        Iltimos, avval simptomlarni kiriting.
      </div>
    `;
    return;
  }

  resultBox.innerHTML = `
    <div style="color:#1565c0;font-weight:600;">
      Tahlil qilinmoqda...
    </div>
  `;

  const formData = new FormData();
  formData.append("symptoms", symptoms);
  formData.append("age", age);
  formData.append("duration", duration);

  if (file) {
    formData.append("symptomFile", file);
  }

  try {
    const response = await fetch("/api/check-symptoms", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      resultBox.innerHTML = `
        <div style="color:#c62828;font-weight:600;">
          ${data.message || "Xatolik yuz berdi."}
        </div>
      `;
      return;
    }

    resultBox.innerHTML = `
      <div style="
        background:#f8fbff;
        border:1px solid #d9e8ff;
        border-radius:14px;
        padding:16px;
        line-height:1.7;
        color:#22324d;
      ">
        <h4 style="margin-bottom:10px;color:#1565c0;">Dastlabki natija</h4>
        <p><strong>Taxminiy holat:</strong> ${data.possibleCondition}</p>
        <p><strong>Umumiy tavsiya:</strong> ${data.advice}</p>
        <p><strong>Shoshilinchlik darajasi:</strong> ${data.urgency}</p>
        ${
          data.fileName
            ? `<p><strong>Yuklangan fayl:</strong> ${data.fileName}</p>`
            : ""
        }
        <div style="
          margin-top:12px;
          padding:12px;
          background:#fff8e1;
          border-radius:10px;
          color:#7a5b00;
          font-size:14px;
        ">
          Diqqat: bu professional tashxis emas. Aniq xulosa uchun shifokorga murojaat qiling.
        </div>
      </div>
    `;
  } catch (error) {
    resultBox.innerHTML = `
      <div style="color:#c62828;font-weight:600;">
        Server bilan ulanishda xatolik yuz berdi.
      </div>
    `;
    console.error(error);
  }
}