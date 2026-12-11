import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


def test_health_responde_200(client):
    respuesta = client.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"status": "roto"}


def test_alta_de_herramienta_aparece_en_la_lista(client):
    respuesta = client.post(
        "/herramientas",
        data={"nombre": "Nmap", "categoria": "Escáner", "descripcion": "Escáner de puertos"},
        follow_redirects=True,
    )
    assert respuesta.status_code == 200
    assert "Nmap" in respuesta.get_data(as_text=True)


def test_alta_con_datos_no_validos_da_400(client):
    respuesta = client.post("/herramientas", data={"nombre": "", "categoria": "Inventada"})
    assert respuesta.status_code == 400
