import os
import sys
import requests


def write_output(text):
    with open("review_output.md", "w", encoding="utf-8") as f:
        f.write(text)


def get_fallback_models(api_key):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        resp = requests.get(url, timeout=30)
        if not resp.ok:
            return []
        found = []
        for m in resp.json().get("models", []):
            name = m.get("name", "").replace("models/", "")
            methods = m.get("supportedGenerationMethods", [])
            if "generateContent" in methods and "gemini" in name and "embedding" not in name:
                found.append(name)
        return found[:3]
    except Exception:
        return []


def call_gemini_api(api_key, guidelines, pr_diff):
    models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    payload = {
        "systemInstruction": {
            "parts": [{"text": guidelines}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Audita ÚNICAMENTE las líneas agregadas o modificadas en este GIT DIFF:\n"
                            f"```diff\n{pr_diff}\n```"
                        )
                    }
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.0
        },
    }

    errors = []
    tried = set()

    def try_models(model_list):
        for model in model_list:
            if model in tried:
                continue
            tried.add(model)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            response = requests.post(url, json=payload, timeout=60)
            print(f"Modelo: {model} | HTTP Status: {response.status_code}")

            if not response.ok:
                errors.append(f"{model} -> HTTP {response.status_code}: {response.text[:400]}")
                continue

            data = response.json()
            candidates = data.get("candidates", [])
            if candidates and candidates[0].get("content", {}).get("parts"):
                return candidates[0]["content"]["parts"][0]["text"].strip()

            errors.append(f"{model} -> Respuesta sin contenido: {response.text[:400]}")
        return None

    result = try_models(models)
    if result:
        return result

    fallback_models = get_fallback_models(api_key)
    result = try_models(fallback_models)
    if result:
        return result

    raise RuntimeError("\n".join(errors))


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

        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("Falta configurar el secreto GEMINI_API_KEY en Settings > Secrets and variables > Actions.")

        result = call_gemini_api(api_key, guidelines, pr_diff)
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
