from pydantic import BaseModel, Field, field_validator

WESTERN = ["shirts", "t_shirts", "trousers", "jeans", "dresses", "skirts", "jackets", "other_western"]
ETHNIC = ["sarees", "kurtas", "kurtis", "lehengas", "salwar_suits", "sherwanis", "other_ethnic"]
CATEGORIES = WESTERN + ETHNIC


class TokenRequest(BaseModel):
    client_id: str
    client_secret: str


class GarmentIn(BaseModel):
    merchant_product_id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    category: str
    image_url: str = ""
    colours: list[str] = []
    sizes: list[str] = []
    variants: list[dict] = []
    eligible: bool = True
    ai_metadata: dict = {}

    @field_validator("category")
    @classmethod
    def _cat(cls, v):
        if v not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}")
        return v


class GarmentPatch(BaseModel):
    name: str | None = None
    description: str | None = None
    category: str | None = None
    image_url: str | None = None
    colours: list[str] | None = None
    sizes: list[str] | None = None
    variants: list[dict] | None = None
    eligible: bool | None = None
    ai_metadata: dict | None = None

    @field_validator("category")
    @classmethod
    def _cat(cls, v):
        if v is not None and v not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}")
        return v


class SessionCreate(BaseModel):
    # Mode A: preselect by RIVISOR garment id or merchant product id. Mode B: leave both empty.
    garment_id: str | None = None
    merchant_product_id: str | None = None
    variant: str | None = None
    permitted_garment_ids: list[str] | None = None


class BootstrapIn(BaseModel):
    code: str
