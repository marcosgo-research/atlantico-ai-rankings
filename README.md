# LLM y economía del Atlántico

¿Cuánto usan los modelos de lenguaje la gente y la economía del Atlántico, frente a lo que cabría
esperar por su ingreso, educación, conectividad y tipo de empleo? ¿Se ve ya alguna huella en el empleo
de Barranquilla?

- `docs/plan_investigacion.md`: pregunta, hipótesis, método y reglas de decisión
- `docs/literatura.md`: lo que ya se sabe y dónde se detiene
- `docs/tangentes.md`: ideas aparcadas
- `data/raw/SOURCES.md`: origen y estado de cada fuente
- `src/cobertura.py`: comprueba la cobertura de las fuentes sin mostrar resultados
- `src/reproduce_entic.py`: reproduce cifras publicadas por el DANE
- `src/brecha.py`: brecha de uso de IA por departamento (resultado principal)
- `src/robustez.py`: pruebas exploratorias (capitales, 31 actividades, cabeceras, atípicos)

Estado: brecha de uso calculada y auditada (`results/auditoria/`). El Atlántico usa IA más de lo esperado, no
menos. Falta medir si ese uso llega a la economía (GEIH, contratos públicos).
