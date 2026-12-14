import json
import os
import sys
import requests


def write_output(text):
    with open("review_output.md", "w", encoding="utf-8") as f:
        f.write(text)


def extract_content(response):
    raw = response.text.strip()
    if not raw:
        raise ValueError(
            f"Cuerpo vacío | HTTP {response.status_code} | URL final: {response.url} | "
            f"Content-Type: {response.headers.get('Content-Type', 'N/A')}"
        )

    if raw.startswith("data:"):
        chunks = []
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("data:") and line != "data: [DONE]":
                part = json.loads(line[5:].strip())
                delta = part.get("choices", [{}])[0].get("delta", {})
                if delta.get("content"):
                    chunks.append(delta["content"])
        if chunks:
            return "".join(chunks).strip()

    try:
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as parse_err:
        raise ValueError(
            f"No es JSON válido ({parse_err}) | HTTP {response.status_code} | "
            f"URL final: {response.url} | Content-Type: {response.headers.get('Content-Type', 'N/A')} | "
            f"Inicio cuerpo: {raw[:500]!r}"
        )


def main():
    try:
        diff_path = sys.argv[1]
        guidelines_path = sys.argv[2]

        with open(diff_path, "r", encoding="utf-8") as f:
            pr_diff = f.read()
        with open(guidelines_path, "r", encoding="utf-8") as f:
            guidelines = f.read()

        if not pr_diff.strip():
            write_output(
                "### Dictamen de Código\n"
                "- **Estado:** **APROBADO**\n"
                "- **Resumen:** No se detectaron cambios en archivos `.java` o `.feature` para auditar."
            )
            sys.exit(0)

        token = os.environ.get("MODELS_TOKEN") or os.environ["GITHUB_TOKEN"]
        url = "https://models.github.ai/inference/chat/completions"

        payload = {
            "model": "openai/gpt-4o-mini",
            "temperature": 0.0,
            "stream": False,
            "messages": [
                {"role": "system", "content": guidelines},
                {
                    "role": "user",
                    "content": f"Audita ÚNICAMENTE las líneas agregadas o modificadas en este GIT DIFF:\n```diff\n{pr_diff}\n```",
                },
            ],
        }

        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        }

        response = requests.post(url, json=payload, headers=headers, timeout=60)
        print(f"HTTP Status: {response.status_code} | URL final: {response.url}")

        if not response.ok:
            raise RuntimeError(
                f"HTTP {response.status_code} | URL final: {response.url} | Body: {response.text[:500]!r}"
            )

        result = extract_content(response)
        write_output(result)

        if "CAMBIOS REQUERIDOS" in result.upper():
            sys.exit(1)
        sys.exit(0)

    except Exception as e:
        print(f"ERROR AUDITORIA -> {e}", file=sys.stderr)
        write_output(f"### Error en Auditoría Automática\n```\n{e}\n```")
        sys.exit(1)


if __name__ == "__main__":
    main()
