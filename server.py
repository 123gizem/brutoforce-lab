from flask import Flask, request, render_template_string
from collections import defaultdict
from time import time

app = Flask(__name__)

# Rate limiting: IP başına başarısız deneme takibi
failed_attempts = defaultdict(lambda: {"count": 0, "timestamp": 0})
MAX_ATTEMPTS = 5
BLOCK_DURATION = 300  # 5 dakika

# "Kurban" sistemdeki gerçek kullanıcı
CORRECT_USERNAME = "admin"
CORRECT_PASSWORD = "123456"

login_page = """
<!doctype html>
<html lang="tr">
  <head>
    <meta charset="utf-8">
    <title>Brute Force Lab Login</title>
  </head>
  <body>
    <h1>Mini Login Sayfası</h1>
    {% if message %}
      <p>{{ message }}</p>
    {% endif %}
    <form method="post">
      <label>Kullanıcı adı:</label>
      <input type="text" name="username"><br><br>
      <label>Şifre:</label>
      <input type="password" name="password"><br><br>
      <button type="submit">Giriş</button>
    </form>
  </body>
</html>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    client_ip = request.remote_addr
    
    if request.method == "POST":
        # Rate limiting kontrolü
        current_time = time()
        attempt_data = failed_attempts[client_ip]
        
        # Blok süresi geçtiyse sıfırla
        if current_time - attempt_data["timestamp"] > BLOCK_DURATION:
            attempt_data["count"] = 0
            attempt_data["timestamp"] = current_time
        
        # IP engelli mi?
        if attempt_data["count"] >= MAX_ATTEMPTS:
            print(f"[BLOCKED] IP {client_ip} rate limit'i aştı! (Engel: {BLOCK_DURATION}s)")
            return "429: Çok fazla deneme. Lütfen daha sonra tekrar deneyin.", 429
        
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # Log kaydı (EDR mantığı için)
        print(f"[LOGIN TRY] user={username} pass={password} ip={client_ip}")

        if username == CORRECT_USERNAME and password == CORRECT_PASSWORD:
            message = "Login başarılı!"
            attempt_data["count"] = 0  # Başarılı giriş sıfırla
        else:
            message = "Login başarısız!"
            attempt_data["count"] += 1
            attempt_data["timestamp"] = current_time
    return render_template_string(login_page, message=message)

@app.route("/")
def index():
    return "Login sayfası: <a href='/login'>/login</a>"

if __name__ == "__main__":
    # Sadece senin bilgisayarında (localhost) çalışıyor
    print("Server başlatılıyor... http://127.0.0.1:5000/")
    try:
        # use_reloader=False: otomatik yeniden başlatıcı kaynaklı beklenmedik kapanmaları engelle
        app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    except Exception as e:
        import traceback
        print("Server bir hata ile kapandı:")
        traceback.print_exc()
