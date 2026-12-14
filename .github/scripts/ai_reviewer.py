import os
import sys
import requests

def write_output(text):
    with open("review_output.md", "w", encoding="utf-8") as f:
        f.write(text)

def main():
    try:
        diff_path = sys.argv[1]
        guidelines_path = sys.argv[2]

        with open(diff_path, "r", encoding="utf-8") as f:
            pr_diff = f.read()
        with open(guidelines_path, "r", encoding="utf-8") as f:
            guidelines = f.read()

        if not pr_diff.strip():
            write_output("### Dictamen de Código\n- **Estado:** **APROBADO**\n- **Resumen:** No se detectaron cambios en archivos `.java` o `.feature` para auditar.")
            sys.exit(0)

        token = os.environ["GITHUB_TOKEN"]
        url = "https://models.github.ai/inference/chat/completions"

        payload = {
            "model": "openai/gpt-4o-mini",
            "temperature": 0.0,
            "stream": False,
            "messages": [
                {"role": "system", "content": guidelines},
                {
                    "role": "user",
                    "content": f"Audita ÚNICAMENTE las líneas agregadas o modificadas en este GIT DIFF:\n```diff\n{pr_diff}\n```"
                }
            ]
        }

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json"
        }

        response = requests.post(url, json=payload, headers=headers, timeout=60)
        print(f"GitHub Models HTTP Status: {response.status_code}")

        if not response.ok or not response.text.strip():
            detail = f"HTTP {response.status_code} | Headers: {dict(response.headers)} | Body: {response.text!r}"
            print(f"ERROR API -> {detail}", file=sys.stderr)
            write_output(f"### Error en Auditoría Automática\nLa API de GitHub Models no devolvió un JSON válido.\n```\n{detail}\n```")
            sys.exit(1)

        data = response.json()
        result = data["choices"][0]["message"]["content"].strip()
        write_output(result)

        if "CAMBIOS REQUERIDOS" in result.upper():
            sys.exit(1)
        else:
            sys.exit(0)

    except Exception as e:
        print(f"ERROR INESPERADO -> {e}", file=sys.stderr)
        write_output(f"### Error en Auditoría Automática\n```\n{e}\n```")
        sys.exit(1)

if __name__ == "__main__":
    main()
