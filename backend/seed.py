"""Reset the dev database with demo tenants, domains, credentials and garments.

DEV ONLY: the client secrets below are fixed test values for local development.
Run:  .venv\\Scripts\\python seed.py
"""
from PIL import Image, ImageDraw

from app import config
from app.db import Base, SessionLocal, engine
from app.models import Garment, MerchantCredential, Tenant, TenantDomain
from app.security import hash_secret

DEV_CREDENTIALS = {
    # tenant key: (client_id, client_secret)
    "demo": ("cli_demo_fashion", "dev-secret-demo-fashion-change-me"),
    "other": ("cli_other_store", "dev-secret-other-store-change-me"),
    "pending": ("cli_pending_co", "dev-secret-pending-co-change-me"),
}
LOCAL_HOSTS = ["localhost:8000", "127.0.0.1:8000", "localhost:8080", "127.0.0.1:8080"]

GARMENTS = [
    # (merchant_product_id, name, category, colour RGB, shape)
    ("SKU-TS-001", "Classic White Tee", "t_shirts", (240, 240, 240), "top"),
    ("SKU-SH-002", "Blue Oxford Shirt", "shirts", (70, 110, 190), "top"),
    ("SKU-JK-003", "Olive Field Jacket", "jackets", (95, 110, 60), "top"),
    ("SKU-DR-004", "Red Wrap Dress", "dresses", (190, 40, 50), "long"),
    ("SKU-JN-005", "Indigo Slim Jeans", "jeans", (40, 60, 110), "bottom"),
    ("SKU-KU-006", "Saffron Cotton Kurta", "kurtas", (235, 140, 30), "long"),
    ("SKU-KT-007", "Teal Printed Kurti", "kurtis", (20, 140, 140), "long"),
    ("SKU-SA-008", "Maroon Silk Saree", "sarees", (120, 20, 40), "long"),
    ("SKU-LE-009", "Pink Bridal Lehenga", "lehengas", (220, 90, 150), "long"),
    ("SKU-SW-010", "Ivory Sherwani", "sherwanis", (235, 225, 200), "long"),
]


def draw_garment(path, colour, shape):
    """Simple placeholder silhouette with transparency."""
    im = Image.new("RGBA", (300, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = colour + (255,)
    if shape == "top":
        d.polygon([(60, 20), (120, 0), (180, 0), (240, 20), (300, 110), (250, 140), (230, 110),
                   (230, 260), (70, 260), (70, 110), (50, 140), (0, 110)], fill=c)
    elif shape == "bottom":
        d.polygon([(70, 0), (230, 0), (250, 400), (165, 400), (150, 120), (135, 400), (50, 400)], fill=c)
    else:
        d.polygon([(80, 20), (120, 0), (180, 0), (220, 20), (280, 100), (240, 125), (225, 100),
                   (270, 400), (30, 400), (75, 100), (60, 125), (20, 100)], fill=c)
    d.text((110, 180), "RIVISOR\nmock", fill=(255, 255, 255, 200))
    im.save(path)


def main():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    img_dir = config.MEDIA_DIR / "garments"
    img_dir.mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    tenants = {
        "demo": Tenant(id="ten_demo_fashion", name="Demo Fashion", status="active"),
        "other": Tenant(id="ten_other_store", name="Other Store", status="active"),
        "pending": Tenant(id="ten_pending_co", name="Pending Co", status="pending"),
    }
    db.add_all(tenants.values())
    db.flush()
    for key, (cid, secret) in DEV_CREDENTIALS.items():
        db.add(MerchantCredential(client_id=cid, tenant_id=tenants[key].id, secret_hash=hash_secret(secret)))
    for key in ("demo", "other"):
        for h in LOCAL_HOSTS:
            db.add(TenantDomain(tenant_id=tenants[key].id, hostname=h, verified=True))
    for i, (sku, name, cat, colour, shape) in enumerate(GARMENTS):
        fname = f"{sku.lower()}.png"
        draw_garment(img_dir / fname, colour, shape)
        tenant = tenants["demo"] if i < 8 else tenants["other"]
        db.add(Garment(tenant_id=tenant.id, merchant_product_id=sku, name=name, category=cat,
                       image_url=f"media/garments/{fname}", colours=["default"], sizes=["S", "M", "L"],
                       variants=[{"sku": f"{sku}-{s}", "size": s} for s in ("S", "M", "L")],
                       description=f"Demo {cat.replace('_', ' ')}"))
    db.commit()
    print("Seeded. Dev credentials (also in seed.py):")
    for key, (cid, secret) in DEV_CREDENTIALS.items():
        print(f"  {tenants[key].name:13} [{tenants[key].status}]  client_id={cid}")


if __name__ == "__main__":
    main()
