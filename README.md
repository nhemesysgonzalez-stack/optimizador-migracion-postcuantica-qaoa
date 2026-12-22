# 🛡️ PQC Quantum Cockpit · Optimizador de Migración Post-Cuántica (QAOA)

**Suite ejecutiva de priorización de Inventario Criptográfico (CBOM) ante la amenaza combinada de Inteligencia Artificial + Computación Cuántica (Horizonte Q-Day 2027).**

Diseñado para impulsar la **Criptoagilidad** en organizaciones de **Europa (marcos NIS2 / DORA)** y **Latinoamérica (Banca e Infraestructuras Críticas)** mediante optimización híbrida cuántico-clásica (**IBM Qiskit QAOA**), programación lineal entera exacta (**MILP**) y simulación estocástica **Monte Carlo**.

https://optimizador-migracion-postcuantica.streamlit.app/


<img width="1624" height="777" alt="Captura de pantalla 2026-12-22 144229" src="https://github.com/user-attachments/assets/bad3bed7-5940-4022-9988-d2931a055d0d" />
<img width="1634" height="800" alt="Captura de pantalla 2026-12-22 144220" src="https://github.com/user-attachments/assets/300ede37-be9e-4a01-ab97-d441063d3dc2" />
<img width="1673" height="865" alt="Captura de pantalla 2026-12-22 144138" src="https://github.com/user-attachments/assets/7697c165-0cc4-4343-9bb3-981c90ea2adc" />



## 🎯 ¿Qué problema de negocio resuelve?
* **Ataques *Harvest Now, Decrypt Later* (HNDL):** Atacantes capturan hoy datos cifrados con algoritmos vulnerables (`RSA-2048`, `ECC-P256`) para descifrarlos en cuanto madure el hardware cuántico o el criptoanálisis asistido por IA.
* **Restricción real de presupuesto y latencia de red:** Ninguna organización puede migrar todos sus activos simultáneamente a estándares **NIST PQC (`ML-KEM`, `ML-DSA`, `SLH-DSA`)** sin disparar costes ni añadir latencia excesiva (`+ms`) en servicios críticos.
* **Dependencias criptográficas encadenadas:** Garantiza que no se migre una pasarela de pagos o historial clínico dejando sin blindar su Autoridad Certificadora raíz (`PKI`) o `VPN` corporativa (`0 dependencias rotas`).

## 📋 Guía Rápida para Cargar tu Propio Inventario (CSV)
1. Pulsa **Descargar Plantilla CBOM (.csv)** dentro de la aplicación para obtener la estructura exacta.
2. Rellena tus activos manteniendo intactos los nombres de las 10 columnas:
   * **Columnas de texto libre:** `ID`, `Activo Crítico`, `Sector`, `Cifrado Actual`, `Estándar NIST PQC`.
   * **Columnas estrictamente numéricas (sin símbolos de moneda ni unidades):** `Vida Secreto (Años)`, `Impacto Brecha (k€)`, `Coste Migración (k€)`, `Latencia PQC (+ms)`.
   * **Dependencias (`Depende de`):** Escribe el `ID` del activo base (ej. `ACT-04`) si requiere migración previa, o escribe `Ninguna`.
3. Sube el archivo en el cargador superior; todo el procesamiento se ejecuta en memoria RAM bajo arquitectura **Privacidad Zero-Storage**.

## 🏗️ Arquitectura del Proyecto
```text
optimizador-migracion-postcuantica-qaoa/
├── app.py                  # Interfaz ejecutiva en Streamlit (Privacidad Zero-Storage + CSV)
├── src/
│   └── pqc_engine.py       # Motor de scoring de riesgo, QAOA (Qiskit), MILP (SciPy) y Monte Carlo
├── tests/
│   └── test_pqc.py         # Pruebas unitarias automatizadas con Pytest
└── requirements.txt        # Dependencias del entorno
```

## ⚖️ Honestidad Técnica y Doble Verificación
Este simulador es una herramienta cuantitativa de apoyo a la decisión estratégica. No sustituye una auditoría criptográfica formal de código o red (CBOM real), pruebas de estrés en laboratorio ni el criterio de ingenieros de ciberseguridad certificados; se recomienda **doble verificación técnica y validación en entorno de preproducción** antes de ejecutar cambios criptográficos.

---

## 👩‍💻 Autoría y Contacto para Desarrollos a Medida
Desarrollado por **Cindy** — *Especialista en Optimización Cuántica Aplicada (Qiskit), Ciencia de Datos y Soluciones Industriales en Python.*

¿Necesitas adaptar este modelo a la arquitectura criptográfica, restricciones operativas o marco regulatorio específico de tu organización?
* **Contacto directo:** `nhemesysgonzalez@gmail.com`
* **GitHub:** [@nhemesysgonzalez-stack](https://github.com)
