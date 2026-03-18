#!/usr/bin/env python3
"""
Uygulama konfigürasyonu için FIELD_ENCRYPTION_KEY ve DB_PASSWORD_ENCRYPTED
değerlerini üreten yardımcı araç.

Kullanım / Usage:
    python3 generate_secrets.py [output_file]

    output_file: İsteğe bağlı çıktı dosyası yolu (varsayılan: secrets.env)
                 Optional output file path (default: secrets.env)

Gereksinimler / Requirements:
    pip install cryptography
"""

import sys
import getpass
import datetime
import os
import stat

try:
    from cryptography.fernet import Fernet
except ImportError:
    print("HATA: 'cryptography' paketi bulunamadı.")
    print("Yüklemek için: pip install cryptography")
    sys.exit(1)


DEFAULT_OUTPUT_FILE = "secrets.env"


def generate_field_encryption_key() -> bytes:
    """256-bit rastgele şifreleme anahtarı üretir (URL-safe base64 kodlu)."""
    return Fernet.generate_key()


def encrypt_password(key: bytes, password: str) -> str:
    """Verilen şifreyi Fernet simetrik şifrelemesiyle şifreler."""
    fernet = Fernet(key)
    encrypted = fernet.encrypt(password.encode("utf-8"))
    return encrypted.decode("utf-8")


def main() -> None:
    # Çıktı dosyasını komut satırı argümanından veya varsayılandan belirle
    if len(sys.argv) > 1:
        output_path = os.path.abspath(sys.argv[1])
    else:
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), DEFAULT_OUTPUT_FILE)

    print("=" * 55)
    print("  FIELD_ENCRYPTION_KEY & DB_PASSWORD_ENCRYPTED Üreteci")
    print("=" * 55)
    print()

    # MySQL şifresini güvenli biçimde al (ekrana yansımaz)
    db_password = getpass.getpass("MySQL şifresi: ")

    if not db_password:
        print("HATA: Şifre boş olamaz.")
        sys.exit(1)

    # Anahtar üret ve şifreyi şifrele
    key = generate_field_encryption_key()
    key_str = key.decode("utf-8")
    encrypted_password = encrypt_password(key, db_password)

    # Çıktı içeriğini hazırla
    timestamp = datetime.datetime.now().isoformat(timespec="seconds")
    output_lines = [
        "# Otomatik üretildi — VERSİYON KONTROLÜNE EKLEMEYİN",
        f"# Oluşturulma tarihi: {timestamp}",
        "",
        f"FIELD_ENCRYPTION_KEY={key_str}",
        f"DB_PASSWORD_ENCRYPTED={encrypted_password}",
        "",
    ]
    output_content = "\n".join(output_lines)

    # Dosyaya yaz ve izinleri sadece sahiple sınırla (0600)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output_content)
    os.chmod(output_path, stat.S_IRUSR | stat.S_IWUSR)

    # Konsola da yazdır
    print()
    print("✓ Başarıyla üretildi!")
    print()
    print(f"FIELD_ENCRYPTION_KEY={key_str}")
    print(f"DB_PASSWORD_ENCRYPTED={encrypted_password}")
    print()
    print(f"✓ Dosyaya kaydedildi: {output_path}")
    print()
    print("⚠  UYARI: secrets.env dosyasını güvende tutun,")
    print("   versiyon kontrolüne (git) EKLEMEYİN!")


if __name__ == "__main__":
    main()
