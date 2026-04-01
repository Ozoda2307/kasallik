const express = require("express");
const multer = require("multer");
const path = require("path");
const fs = require("fs");

const app = express();
const PORT = 3000;

if (!fs.existsSync("uploads")) {
  fs.mkdirSync("uploads");
}

const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, "uploads/");
  },
  filename: function (req, file, cb) {
    const uniqueName = Date.now() + "-" + file.originalname.replace(/\s+/g, "_");
    cb(null, uniqueName);
  }
});

const upload = multer({ storage });

app.use(express.static(__dirname));
app.use("/uploads", express.static(path.join(__dirname, "uploads")));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

function analyzeSymptoms(symptoms, age, duration) {
  const text = symptoms.toLowerCase();

  let possibleCondition = "Umumiy holatni aniqlash uchun ma’lumot yetarli emas";
  let advice = "Ko‘proq simptom kiriting va shifokor bilan maslahatlashing.";
  let urgency = "Oddiy";

  if (
    text.includes("isitma") ||
    text.includes("fever") ||
    text.includes("температура")
  ) {
    possibleCondition = "Infeksiya yoki shamollash alomatlari bo‘lishi mumkin";
    advice =
      "Ko‘proq suyuqlik iching, tana haroratini kuzating va holat yomonlashsa shifokorga murojaat qiling.";
    urgency = "O‘rta";
  }

  if (
    text.includes("yo'tal") ||
    text.includes("yotal") ||
    text.includes("cough") ||
    text.includes("кашель")
  ) {
    possibleCondition = "Nafas yo‘llari bilan bog‘liq muammo bo‘lishi mumkin";
    advice =
      "Issiq ichimlik iching, dam oling, uzoq davom etsa yoki nafas qisishi bo‘lsa shifokorga murojaat qiling.";
    urgency = "O‘rta";
  }

  if (
    text.includes("bosh og'rig'i") ||
    text.includes("bosh ogriq") ||
    text.includes("headache") ||
    text.includes("головная боль")
  ) {
    possibleCondition =
      "Charchoq, bosim o‘zgarishi yoki stress bilan bog‘liq bo‘lishi mumkin";
    advice =
      "Dam oling, suv iching, og‘riq kuchaysa yoki takrorlansa tekshiruvdan o‘ting.";
    urgency = "Oddiy";
  }

  if (
    text.includes("holsizlik") ||
    text.includes("zaiflik") ||
    text.includes("weakness") ||
    text.includes("слабость")
  ) {
    possibleCondition =
      "Umumiy holsizlanish, vitamin yetishmovchiligi yoki infeksiya alomati bo‘lishi mumkin";
    advice =
      "Dam olish, to‘g‘ri ovqatlanish va zarurat bo‘lsa tahlil topshirish tavsiya etiladi.";
    urgency = "Oddiy";
  }

  if (
    text.includes("nafas") ||
    text.includes("nafas qisishi") ||
    text.includes("breathing") ||
    text.includes("shortness of breath") ||
    text.includes("одышка")
  ) {
    possibleCondition = "Nafas tizimi bilan bog‘liq jiddiy holat ehtimoli bor";
    advice =
      "Tezroq shifokorga murojaat qiling. Nafas olish qiyinlashsa zudlik bilan yordam chaqiring.";
    urgency = "Yuqori";
  }

  if (
    text.includes("ko'krak") ||
    text.includes("kokrak") ||
    text.includes("chest pain") ||
    text.includes("боль в груди")
  ) {
    possibleCondition = "Ko‘krak bilan bog‘liq jiddiy holat ehtimoli bor";
    advice = "Zudlik bilan tibbiy yordamga murojaat qilish tavsiya etiladi.";
    urgency = "Juda yuqori";
  }

  if (age && Number(age) >= 60) {
    advice += " Yosh omili sabab ehtiyotkor kuzatuv tavsiya etiladi.";
  }

  if (
    duration &&
    (duration.includes("hafta") ||
      duration.includes("uzoq") ||
      duration.includes("долго"))
  ) {
    advice += " Simptomlar uzoq davom etgani uchun shifokor ko‘rigidan o‘tish muhim.";
    if (urgency === "Oddiy") urgency = "O‘rta";
  }

  return { possibleCondition, advice, urgency };
}

app.post("/api/check-symptoms", upload.single("symptomFile"), (req, res) => {
  try {
    const { symptoms, age, duration } = req.body;

    if (!symptoms || !symptoms.trim()) {
      return res.status(400).json({
        message: "Simptomlar kiritilmadi."
      });
    }

    const analysis = analyzeSymptoms(symptoms, age, duration);

    res.json({
      ...analysis,
      fileName: req.file ? req.file.originalname : null
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({
      message: "Server xatoligi yuz berdi."
    });
  }
});

app.listen(PORT, () => {
  console.log(`Server ishga tushdi: http://localhost:${PORT}`);
});