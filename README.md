# PerfilX

🟠 Herramienta OSINT para descubrir y analizar perfiles sociales cruzados a partir de un nombre de usuario o email.

## Características

- Busca en múltiples plataformas: GitHub, Reddit, Twitter/X, Instagram, LinkedIn, Pastebin, Medium, YouTube.
- Extrae fragmentos de biografía para comparación.
- Estima probabilidad de que diferentes perfiles pertenezcan a la misma persona.
- Comprueba si un email está en bases de datos filtradas públicas (`haveibeenpwned`).
- Exporta resultados a JSON o CSV.

## Uso

```bash
python perfilx.py --user johndoe --email johndoe@example.com --out resultados.json --fmt json
```

## Instalación

```bash
pip install -r requirements.txt
```

