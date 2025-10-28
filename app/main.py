from fastapi import FastAPI
from app.database import Base, engine
from app.modules.auth.routes import router as auth_router
from app.modules.customers.routes import router as customer_router
from app.modules.iprs.routes import router as iprs_router
from app.modules.kra.routes import router as kra_router
from app.modules.lexisnexis.routes import router as lexis_router


Base.metadata.create_all(bind=engine)


app = FastAPI(title="eKYC Screening System")


app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(iprs_router)
app.include_router(kra_router)
app.include_router(lexis_router)