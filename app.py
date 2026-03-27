from flask import Flask, request, jsonify, send_from_directory
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv # Kütüphaneyi içe aktar

# .env dosyasındaki değişkenleri sisteme yükler
load_dotenv() 

app = Flask(__name__, static_folder=".")

# Artık ikinci parametre olarak şifreleri yazmıyoruz!
# Eğer .env dosyasında (veya Railway'de) bu değerler yoksa None döner.
GMAIL_ADRESIN = os.environ.get("GMAIL_ADRESIN")
GMAIL_SIFRESI = os.environ.get("GMAIL_SIFRESI")
ALICI_MAIL    = os.environ.get("ALICI_MAIL")

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/tesekkur")
def tesekkur():
    return send_from_directory(".", "tesekkur.html")

@app.route("/numara-gonder", methods=["POST"])
def numara_gonder():
    data = request.get_json()
    numara = data.get("numara", "").strip()

    if not numara:
        return jsonify({"basari": False, "mesaj": "Numara boş olamaz."}), 400

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"📱 Yeni Numara Geldi: {numara}"
        msg["From"]    = GMAIL_ADRESIN
        msg["To"]      = ALICI_MAIL

        html = f"""
        <html><body style="font-family:Arial,sans-serif;background:#0a0a0a;color:#fff;padding:40px;">
          <div style="max-width:480px;margin:auto;background:#111;border:1px solid #333;border-radius:16px;padding:36px;">
            <h2 style="color:#c9a96e;margin-top:0;">Yeni Numara Geldi 🎯</h2>
            <p style="font-size:28px;letter-spacing:4px;color:#fff;background:#1a1a1a;
                      padding:20px;border-radius:10px;text-align:center;">
              {numara}
            </p>
            <p style="color:#888;font-size:13px;">Bu mesaj otomatik olarak gönderilmiştir.</p>
          </div>
        </body></html>
        """

        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADRESIN, GMAIL_SIFRESI)
            server.sendmail(GMAIL_ADRESIN, ALICI_MAIL, msg.as_string())

        return jsonify({"basari": True, "mesaj": "Numara başarıyla gönderildi."})

    except Exception as e:
        return jsonify({"basari": False, "mesaj": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
