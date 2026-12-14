import os
import sys
import requests

def main():
    diff_path = sys.argv[1]
    guidelines_path = sys.argv[2]

    with open(diff_path, "r", encoding="utf-8") as f:
        pr_diff = f.read()
    with open(guidelines_path, "r", encoding="utf-8") as f:
        guidelines = f.read()

    if not pr_diff.strip():
        with open("review_output.md", "w", encoding="utf-8") as f:
            f.write("### Dictamen de Código\n- **Estado:** **APROBADO**\n- **Resumen:** No se detectaron cambios en archivos `.java` o `.feature` para auditar.")
        sys.exit(0)

    token = os.environ["GITHUB_TOKEN"]
    url = "https://models.github.ai/inference/chat/completions"

    payload = {
        "model": "openai/gpt-4o-mini",
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": guidelines},
            {
                "role": "user",
                "content": f"Audita ÚNICAMENTE las líneas agregadas o modificadas en este GIT DIFF:\n```diff\n{pr_diff}\n```"
            }
        ]
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=payload, headers=headers, timeout=60)
    response.raise_for_status()

    result = response.json()["choices"][0]["message"]["content"].strip()

    with open("review_output.md", "w", encoding="utf-8") as f:
        f.write(result)

    # Si el dictamen indica CAMBIOS REQUERIDOS, rechaza (exit 1); de lo contrario aprueba (exit 0)
    if "CAMBIOS REQUERIDOS" in result.upper():
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
