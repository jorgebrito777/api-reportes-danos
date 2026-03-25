from fastapi import FastAPI, HTTPException, Query, status
from app.models import DamageReport, DamageUpdate
from app.database import damage_reports
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(title="API Reporte de Daños Técnicos", version="1.0.0")

@app.get("/", status_code=status.HTTP_200_OK)
def root():
    logger.info("Acceso a endpoint raíz")
    return {
        "message": "Bienvenido al API de Reporte de Daños Técnicos",
        "status": "ok"
    }

@app.get("/health", status_code=status.HTTP_200_OK)
def health():
    logger.info("Health check ejecutado")
    return {
        "service": "running"
    }

@app.get("/damages", status_code=status.HTTP_200_OK)
def get_damages(estado: str | None = Query(default=None)):
    logger.info(f"Consulta de reportes - filtro estado: {estado}")
    if estado is None:
        return {
            "total": len(damage_reports),
            "data": damage_reports
        }

    filtrados = [r for r in damage_reports if r["estado"].lower() == estado.lower()]

    return {
        "total": len(filtrados),
        "data": filtrados
    }

@app.get("/damages/{damage_id}", status_code=status.HTTP_200_OK)
def get_damage(damage_id: int):
    logger.info(f"Consulta de reporte ID: {damage_id}")

    if damage_id < 0 or damage_id >= len(damage_reports):
        raise HTTPException(status_code=404, detail="Reporte no encontrado")
    return damage_reports[damage_id]

@app.post("/damages", status_code=status.HTTP_201_CREATED)
def create_damage(report: DamageReport):
    new_report = report.model_dump()
    new_report["id"] = len(damage_reports)
    damage_reports.append(new_report)

    logger.info(f"Reporte creado ID: {new_report['id']}")

    return {
        "message": "Reporte creado correctamente",
        "data": new_report
    }

@app.put("/damages/{damage_id}", status_code=status.HTTP_200_OK)
def update_damage(damage_id: int, update: DamageUpdate):
    logger.info(f"Actualización de reporte ID: {damage_id}")
    if damage_id < 0 or damage_id >= len(damage_reports):
        logger.error(f"Intento de actualizar reporte inexistente ID: {damage_id}")
        raise HTTPException(status_code=404, detail="Reporte no encontrado")

    report = damage_reports[damage_id]

    if update.estado is not None:
        report["estado"] = update.estado

    if update.tecnico_asignado is not None:
        report["tecnico_asignado"] = update.tecnico_asignado

    if update.descripcion is not None:
        report["descripcion"] = update.descripcion

    logger.info(f"Reporte actualizado ID: {damage_id}")
    return {
        "message": "Reporte actualizado correctamente",
        "data": report
    }