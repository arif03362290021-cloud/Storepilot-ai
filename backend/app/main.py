from datetime import date
from fastapi import FastAPI, Depends, HTTPException, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from .config import settings
from .database import Base, engine, get_db
from . import models, schemas
from .ai_service import ask_ai
from .security import hash_password, verify_password, create_token, set_session_cookie, COOKIE_NAME, get_current_user

if len(settings.jwt_secret) < 32:
    raise RuntimeError("Set JWT_SECRET in backend/.env to a random secret of at least 32 characters.")
Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_credentials=True, allow_methods=["GET","POST","PUT","DELETE","OPTIONS"], allow_headers=["Content-Type"])
class OriginGuardMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            if origin and origin.rstrip("/") != settings.frontend_origin.rstrip("/"):
                return Response(content='{"detail":"Origin not allowed"}', status_code=403, media_type="application/json")
        return await call_next(request)

app.add_middleware(OriginGuardMiddleware)


def user_payload(user, business):
    return {"id":user.id,"full_name":user.full_name,"email":user.email,"business_id":business.id,"business_name":business.name}

@app.get("/api/health")
def health(): return {"status":"ok","app":settings.app_name,"version":"2.0.0"}

@app.post("/api/auth/register", status_code=201)
def register(payload: schemas.RegisterIn, response: Response, db: Session=Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(models.User).filter(func.lower(models.User.email)==email).first(): raise HTTPException(409,"An account with this email already exists.")
    business=models.Business(name=payload.business_name.strip()); db.add(business); db.flush()
    user=models.User(business_id=business.id,email=email,password_hash=hash_password(payload.password),full_name=payload.full_name.strip()); db.add(user)
    try: db.commit(); db.refresh(user); db.refresh(business)
    except IntegrityError: db.rollback(); raise HTTPException(409,"An account with this email already exists.")
    set_session_cookie(response,create_token(user.id)); return {"user":user_payload(user,business)}

@app.post("/api/auth/login")
def login(payload: schemas.LoginIn, response: Response, db: Session=Depends(get_db)):
    user=db.query(models.User).filter(func.lower(models.User.email)==payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password,user.password_hash): raise HTTPException(401,"Email or password is incorrect.")
    business=db.get(models.Business,user.business_id)
    set_session_cookie(response,create_token(user.id)); return {"user":user_payload(user,business)}

@app.get("/api/auth/me")
def me(user: models.User=Depends(get_current_user), db: Session=Depends(get_db)):
    business=db.get(models.Business,user.business_id); return {"user":user_payload(user,business)}

@app.post("/api/auth/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME,path="/",httponly=True,secure=settings.cookie_secure,samesite=settings.cookie_samesite); return {"ok":True}

@app.get("/api/dashboard")
def dashboard(user: models.User=Depends(get_current_user),db: Session=Depends(get_db)):
    today=date.today(); bid=user.business_id
    sales_today=db.query(func.coalesce(func.sum(models.Sale.total),0)).filter(models.Sale.business_id==bid,func.date(models.Sale.created_at)==today).scalar()
    expenses_today=db.query(func.coalesce(func.sum(models.Expense.amount),0)).filter(models.Expense.business_id==bid,func.date(models.Expense.created_at)==today).scalar()
    product_count=db.query(models.Product).filter(models.Product.business_id==bid).count()
    low_stock=db.query(models.Product).filter(models.Product.business_id==bid,models.Product.stock<=5).order_by(models.Product.stock.asc()).limit(8).all()
    recent_sales=db.query(models.Sale).filter(models.Sale.business_id==bid).order_by(models.Sale.created_at.desc()).limit(6).all()
    return {"sales_today":round(float(sales_today),2),"expenses_today":round(float(expenses_today),2),"estimated_profit_today":round(float(sales_today)-float(expenses_today),2),"product_count":product_count,"low_stock":[{"id":p.id,"name":p.name,"stock":p.stock} for p in low_stock],"recent_sales":[{"id":s.id,"product_name":s.product_name,"quantity":s.quantity,"total":s.total,"created_at":s.created_at.isoformat()} for s in recent_sales]}

@app.get("/api/products",response_model=list[schemas.ProductOut])
def list_products(user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    return db.query(models.Product).filter(models.Product.business_id==user.business_id).order_by(models.Product.created_at.desc()).all()

@app.post("/api/products",response_model=schemas.ProductOut,status_code=201)
def create_product(payload:schemas.ProductIn,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    product=models.Product(business_id=user.business_id,**payload.model_dump());db.add(product)
    try:db.commit();db.refresh(product);return product
    except IntegrityError:db.rollback();raise HTTPException(409,"SKU already exists in this business.")

@app.put("/api/products/{product_id}",response_model=schemas.ProductOut)
def update_product(product_id:int,payload:schemas.ProductIn,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    product=db.query(models.Product).filter(models.Product.id==product_id,models.Product.business_id==user.business_id).first()
    if not product:raise HTTPException(404,"Product not found")
    for k,v in payload.model_dump().items():setattr(product,k,v)
    try:db.commit();db.refresh(product);return product
    except IntegrityError:db.rollback();raise HTTPException(409,"SKU already exists in this business.")

@app.delete("/api/products/{product_id}",status_code=204)
def delete_product(product_id:int,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    product=db.query(models.Product).filter(models.Product.id==product_id,models.Product.business_id==user.business_id).first()
    if not product:raise HTTPException(404,"Product not found")
    if db.query(models.Sale).filter(models.Sale.product_id==product_id,models.Sale.business_id==user.business_id).first():raise HTTPException(409,"This product has sales history and cannot be deleted.")
    db.delete(product);db.commit()

@app.get("/api/sales",response_model=list[schemas.SaleOut])
def list_sales(user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    rows=db.query(models.Sale).filter(models.Sale.business_id==user.business_id).order_by(models.Sale.created_at.desc()).limit(100).all()
    return [{"id":s.id,"product_name":s.product_name,"quantity":s.quantity,"unit_price":s.unit_price,"total":s.total,"created_at":s.created_at.isoformat()} for s in rows]

@app.post("/api/sales",response_model=schemas.SaleOut,status_code=201)
def create_sale(payload:schemas.SaleIn,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    product=db.query(models.Product).filter(models.Product.id==payload.product_id,models.Product.business_id==user.business_id).with_for_update().first()
    if not product:raise HTTPException(404,"Product not found")
    if product.stock<payload.quantity:raise HTTPException(400,f"Insufficient stock. Available: {product.stock}")
    price=payload.unit_price if payload.unit_price is not None else product.price
    sale=models.Sale(business_id=user.business_id,product_id=product.id,product_name=product.name,quantity=payload.quantity,unit_price=price,total=round(price*payload.quantity,2))
    try:product.stock-=payload.quantity;db.add(sale);db.commit();db.refresh(sale)
    except Exception:db.rollback();raise
    return {"id":sale.id,"product_name":sale.product_name,"quantity":sale.quantity,"unit_price":sale.unit_price,"total":sale.total,"created_at":sale.created_at.isoformat()}

@app.get("/api/expenses",response_model=list[schemas.ExpenseOut])
def list_expenses(user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    return db.query(models.Expense).filter(models.Expense.business_id==user.business_id).order_by(models.Expense.created_at.desc()).limit(100).all()

@app.post("/api/expenses",response_model=schemas.ExpenseOut,status_code=201)
def create_expense(payload:schemas.ExpenseIn,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=models.Expense(business_id=user.business_id,**payload.model_dump());db.add(item);db.commit();db.refresh(item);return item

@app.delete("/api/expenses/{expense_id}",status_code=204)
def delete_expense(expense_id:int,user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    item=db.query(models.Expense).filter(models.Expense.id==expense_id,models.Expense.business_id==user.business_id).first()
    if not item:raise HTTPException(404,"Expense not found")
    db.delete(item);db.commit()

@app.get("/api/reports")
def reports(user:models.User=Depends(get_current_user),db:Session=Depends(get_db)):
    bid=user.business_id;sales=db.query(func.coalesce(func.sum(models.Sale.total),0)).filter(models.Sale.business_id==bid).scalar();expenses=db.query(func.coalesce(func.sum(models.Expense.amount),0)).filter(models.Expense.business_id==bid).scalar();units=db.query(func.coalesce(func.sum(models.Sale.quantity),0)).filter(models.Sale.business_id==bid).scalar()
    return {"total_sales":round(float(sales),2),"total_expenses":round(float(expenses),2),"estimated_net":round(float(sales)-float(expenses),2),"units_sold":int(units)}

def get_business_context(db: Session, user):
    bid = user.business_id
    products = db.query(models.Product).filter(models.Product.business_id == bid).order_by(models.Product.created_at.desc()).limit(20).all()
    low_stock = [p for p in products if p.stock <= 5]
    sales = db.query(func.coalesce(func.sum(models.Sale.total), 0)).filter(models.Sale.business_id == bid).scalar()
    expenses = db.query(func.coalesce(func.sum(models.Expense.amount), 0)).filter(models.Expense.business_id == bid).scalar()
    units = db.query(func.coalesce(func.sum(models.Sale.quantity), 0)).filter(models.Sale.business_id == bid).scalar()
    return {
        "product_count": len(products),
        "products": [{"name": p.name, "price": p.price, "stock": p.stock} for p in products],
        "low_stock_alerts": [{"name": p.name, "stock": p.stock} for p in low_stock],
        "low_stock_rule": "StorePilot shows a dashboard alert for every product with 5 or fewer units.",
        "total_sales_pkr": round(float(sales), 2),
        "total_expenses_pkr": round(float(expenses), 2),
        "estimated_net_pkr": round(float(sales) - float(expenses), 2),
        "units_sold": int(units),
    }

@app.post("/api/assistant/chat")
async def assistant_chat(payload: dict, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    message = payload.get("message", "")
    business_context = get_business_context(db, current_user)
    language = payload.get("language", "en")
    reply = await ask_ai(message, business_context, language)

    # AI ne agar JSON bheja hai to asal me Product Add karo
    try:
        import json
        data = json.loads(reply)
        if data.get("action") == "add_product":
            name = data.get("name", "New Product")
            price = float(data.get("price") or 0)
            stock = int(data.get("stock") or 0)

            existing = db.query(models.Product).filter(
                models.Product.business_id == current_user.business_id,
                models.Product.name == name
            ).first()

            if existing:
                existing.stock += stock
                if price > 0:
                    existing.price = price
                db.commit()
                return {"reply": f"{name} update ho gaya. Stock me {stock} aur add ho gaya."}
            else:
                new_product = models.Product(
                    business_id=current_user.business_id,
                    name=name,
                    sku=name.upper().replace(" ", "-")[:60],
                    category="General",
                    price=price,
                    cost=0,
                    stock=stock
                )
                db.add(new_product)
                db.commit()
                return {"reply": f"{name} add ho gaya. Price {price}, Stock {stock}."}
    except Exception:
        pass

    return {"reply": reply}