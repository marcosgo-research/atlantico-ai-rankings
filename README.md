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

- `src/geih/`, `docs/datos_geih.md`: datos de empleo, validados contra el DANE
- `src/huella.py`: cambio en las ocupaciones expuestas de Barranquilla (H4)
- `src/secop/`, `docs/datos_secop.md`: contratos públicos de IA

Estado: brecha de uso auditada. El Atlántico usa IA más de lo esperado, no menos. Empleo y contratos
públicos calculados, pendientes de auditoría: no se detecta huella en el empleo y el sector público compra poco.
