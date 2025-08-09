# perfilx.py (versión extendida)
import argparse
import requests
import json
import csv
import re
from termcolor import colored
from difflib import SequenceMatcher

PLATFORMS = {
    "GitHub": "https://github.com/{user}",
    "Reddit": "https://www.reddit.com/user/{user}",
    "Twitter": "https://x.com/{user}",
    "Instagram": "https://instagram.com/{user}",
    "LinkedIn": "https://www.linkedin.com/in/{user}",
    "Pastebin": "https://pastebin.com/u/{user}",
    "Medium": "https://medium.com/@{user}",
    "YouTube": "https://www.youtube.com/@{user}"
}

HEADERS = {'User-Agent': 'Mozilla/5.0 (PerfilX Recon Tool)'}


def check_profile(username):
    results = []
    for platform, url_template in PLATFORMS.items():
        url = url_template.format(user=username)
        try:
            resp = requests.get(url, headers=HEADERS, timeout=5)
            if resp.status_code == 200:
                bio_snippet = extract_bio(resp.text)
                results.append({
                    "platform": platform,
                    "url": url,
                    "exists": True,
                    "bio": bio_snippet
                })
            else:
                results.append({
                    "platform": platform,
                    "url": url,
                    "exists": False
                })
        except requests.RequestException:
            results.append({
                "platform": platform,
                "url": url,
                "exists": False
            })
    return results


def extract_bio(html):
    bio_match = re.search(r'<meta name="description" content="(.*?)"', html)
    if bio_match:
        return bio_match.group(1)[:200]
    return ""


def estimate_match_score(results):
    bio_matches = 0
    bios = [r['bio'] for r in results if r.get('bio')]
    score = 30
    for i in range(len(bios)):
        for j in range(i + 1, len(bios)):
            ratio = SequenceMatcher(None, bios[i], bios[j]).ratio()
            if ratio > 0.7:
                bio_matches += 1
    if bio_matches:
        score = min(100, 70 + bio_matches * 10)
    return score


def export_results(results, filename, fmt="json"):
    if fmt == "json":
        with open(filename, "w") as f:
            json.dump(results, f, indent=4)
    elif fmt == "csv":
        with open(filename, "w", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["platform", "url", "exists", "bio"])
            writer.writeheader()
            writer.writerows(results)


def check_email_breach(email):
    try:
        resp = requests.get(f"https://haveibeenpwned.com/unifiedsearch/{email}", headers=HEADERS)
        if resp.status_code == 200 and 'breaches' in resp.text:
            return True
    except:
        pass
    return False


def print_summary(results, score, email=None, breached=False):
    print(colored("\n--- Resultados de PerfilX ---", "cyan"))
    for r in results:
        if r['exists']:
            print(colored(f"✔ {r['platform']}: {r['url']}", "green"))
        else:
            print(colored(f"✖ {r['platform']}: No encontrado", "red"))
    print(colored(f"\nProbabilidad de coincidencia entre perfiles: {score}%", "yellow", attrs=["bold"]))
    if email:
        if breached:
            print(colored(f"⚠ El email '{email}' aparece en brechas de datos conocidas.", "red"))
        else:
            print(colored(f"✔ El email '{email}' no aparece en brechas públicas.", "green"))


def main():
    parser = argparse.ArgumentParser(description="PerfilX - Buscador de perfiles OSINT por username/email")
    parser.add_argument("--user", help="Username o handle a buscar")
    parser.add_argument("--email", help="Email a comprobar en brechas de datos")
    parser.add_argument("--out", help="Archivo de salida (opcional)")
    parser.add_argument("--fmt", choices=["json", "csv"], default="json", help="Formato de exportación")
    args = parser.parse_args()

    results = []
    if args.user:
        results = check_profile(args.user)
        score = estimate_match_score(results)
    else:
        score = 0

    breached = False
    if args.email:
        breached = check_email_breach(args.email)

    print_summary(results, score, args.email, breached)

    if args.out:
        export_results(results, args.out, args.fmt)
        print(colored(f"\nExportado a: {args.out}", "cyan"))


if __name__ == "__main__":
    main()
