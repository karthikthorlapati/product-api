from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
import uuid

from .database import SessionLocal, ProductModel
from .cache import get_cached_product, set_cached_product, invalidate_cache
from .schemas import ProductCreate, ProductUpdate, ProductResponse

app = FastAPI(title="High-Performance Product API")

# --- DATABASE SEEDING ---
@app.on_event("startup")
def seed_data():
    db = SessionLocal()
    try:
        if db.query(ProductModel).count() == 0:
            print("Seeding database with sample products...")
            sample_products = [
                ProductModel(id=str(uuid.uuid4()), name="Mechanical Keyboard", description="RGB Backlit", price=89.99, stock_quantity=50),
                ProductModel(id=str(uuid.uuid4()), name="Gaming Mouse", description="16000 DPI", price=45.50, stock_quantity=100),
                ProductModel(id=str(uuid.uuid4()), name="UltraWide Monitor", description="34-inch Curved", price=450.00, stock_quantity=20)
            ]
            db.add_all(sample_products)
            db.commit()
    finally:
        db.close()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- API ENDPOINTS ---

@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = ProductModel(id=str(uuid.uuid4()), **product.dict())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@app.get("/products/{id}", response_model=ProductResponse)
def get_product(id: str, db: Session = Depends(get_db)):
    # 1. Check Redis Cache
    cached_data = get_cached_product(id)
    if cached_data:
        return cached_data

    # 2. Cache Miss -> Query Database
    product = db.query(ProductModel).filter(ProductModel.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # 3. Store in Redis for future requests
    # Use from_orm to ensure the data is compatible with our schema
    product_data = ProductResponse.from_orm(product).dict()
    set_cached_product(product_data)
    
    return product_data

@app.put("/products/{id}", response_model=ProductResponse)
def update_product(id: str, updates: ProductUpdate, db: Session = Depends(get_db)):
    db_product = db.query(ProductModel).filter(ProductModel.id == id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update DB fields
    for key, value in updates.dict(exclude_unset=True).items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)

    # 4. INVALIDATE CACHE (Remove old data from Redis)
    invalidate_cache(id)
    
    return db_product

@app.delete("/products/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(id: str, db: Session = Depends(get_db)):
    product = db.query(ProductModel).filter(ProductModel.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    # 5. INVALIDATE CACHE
    invalidate_cache(id)
    return None

@app.get("/health")
def health_check():
    return {"status": "healthy"}