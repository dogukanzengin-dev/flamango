#!/usr/bin/env python3
"""FLAMANGO ajan koşturucusu.

Bir ajan paketini (ajanlar/<KOD>/) seçilen dil modeliyle terminalde çalıştırır.
Model seçimi LiteLLM üzerinden yapılır; Anthropic (Claude), OpenAI, Gemini,
Ollama (yerel) ve tüm OpenAI-uyumlu uçlar desteklenir.

Kullanım:
    python calistirici/calistir.py --ajan GK
    python calistirici/calistir.py --ajan TIC --model ollama/llama3.1
    FLAMANGO_MODEL=gemini/gemini-2.0-flash python calistirici/calistir.py --ajan HUK

Model örnekleri (LiteLLM adlandırması):
    anthropic/claude-sonnet-4-5      (ANTHROPIC_API_KEY)
    openai/gpt-4o                    (OPENAI_API_KEY)
    gemini/gemini-2.0-flash          (GEMINI_API_KEY)
    ollama/llama3.1                  (yerel; Ollama çalışıyor olmalı)
"""
import argparse, json, os, sqlite3, sys, time
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
AJANLAR = KOK / "ajanlar"
DEFTER = KOK / "omurga" / "defter.db"
SEMA = KOK / "omurga" / "schema.sql"
OTURUMLAR = KOK / "calisma" / "oturumlar"

VARSAYILAN_MODEL = os.environ.get("FLAMANGO_MODEL", "ollama/llama3.1")


def env_yukle():
    dosya = KOK / ".env"
    if dosya.exists():
        for satir in dosya.read_text().splitlines():
            satir = satir.strip()
            if satir and not satir.startswith("#") and "=" in satir:
                k, _, v = satir.partition("=")
                os.environ.setdefault(k.strip(), v.strip())


def defter_hazirla():
    if not DEFTER.exists():
        con = sqlite3.connect(DEFTER)
        con.executescript(SEMA.read_text())
        con.commit()
        con.close()
        print(f"[i] Ortak defter oluşturuldu: {DEFTER.relative_to(KOK)}")


def ajan_paketi(kod: str):
    klasor = AJANLAR / kod
    if not klasor.is_dir():
        mevcut = ", ".join(sorted(p.name for p in AJANLAR.iterdir() if p.is_dir()))
        sys.exit(f"Ajan bulunamadı: {kod}. Mevcut ajanlar: {mevcut}")
    sistem = (klasor / "system-prompt.md").read_text()
    tanim = (klasor / "AJAN.md").read_text()
    return sistem + "\n\n---\n\nROL TANIMIN (özet):\n\n" + tanim


def main():
    ap = argparse.ArgumentParser(description="FLAMANGO ajan koşturucusu")
    ap.add_argument("--ajan", required=True, help="Ajan kodu (örn. GK, TIC, HUK)")
    ap.add_argument("--model", default=VARSAYILAN_MODEL,
                    help=f"LiteLLM model adı (varsayılan: {VARSAYILAN_MODEL})")
    args = ap.parse_args()

    env_yukle()
    try:
        from litellm import completion
    except ImportError:
        sys.exit("litellm kurulu değil. Kurulum: pip install -r calistirici/requirements.txt")

    defter_hazirla()
    OTURUMLAR.mkdir(parents=True, exist_ok=True)
    oturum = OTURUMLAR / f"{args.ajan}-{time.strftime('%Y%m%d-%H%M%S')}.jsonl"

    mesajlar = [{"role": "system", "content": ajan_paketi(args.ajan)}]
    print(f"[i] Ajan: {args.ajan} | Model: {args.model}")
    print("[i] Çıkış için: /q  — kayıt:", oturum.relative_to(KOK))
    while True:
        try:
            soru = input("\nSen> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not soru:
            continue
        if soru in ("/q", "/quit", "/cikis"):
            break
        mesajlar.append({"role": "user", "content": soru})
        try:
            yanit = completion(model=args.model, messages=mesajlar)
        except Exception as e:
            print(f"[!] Model çağrısı başarısız: {e}")
            mesajlar.pop()
            continue
        metin = yanit.choices[0].message.content
        mesajlar.append({"role": "assistant", "content": metin})
        print(f"\n{args.ajan}> {metin}")
        with oturum.open("a") as f:
            f.write(json.dumps({"zaman": time.strftime("%F %T"),
                                "soru": soru, "yanit": metin}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
