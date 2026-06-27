"""
Pydantic v2 Models for Request Validation
==========================================

This module demonstrates schema validation using Pydantic v2.
It is designed to run standalone with:

    python models.py

Requirements
------------
    Python 3.12+
    pip install pydantic email-validator fastapi

Note:
    - EmailStr requires the "email-validator" package.
    - All code below uses Pydantic v2 syntax (field_validator, Field, etc.).
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
# BaseModel  -> base class every Pydantic model inherits from
# EmailStr   -> a special string type that validates proper email format
# Field      -> used to add metadata/constraints (default, description, etc.)
# ValidationError -> the exception Pydantic raises when validation fails
# field_validator -> decorator used to write custom validation logic
from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator
from typing import Optional  # used to mark optional fields


# ===========================================================================
# 1. UserCreate
# ---------------------------------------------------------------------------
# Demonstrates: required vs optional fields, custom validators,
# and automatic email validation.
# ===========================================================================
class UserCreate(BaseModel):
    """Model representing the data needed to create a new user account."""

    # REQUIRED fields (no default value) - the client MUST send these.
    username: str = Field(..., description="Unique username, min 4 characters")
    email: EmailStr = Field(..., description="Must be a valid email address")
    password: str = Field(..., description="Password, min 8 characters")
    age: int = Field(..., description="User age, must be 18 or older")

    # OPTIONAL field - the client MAY skip it; defaults to None.
    phone: Optional[str] = Field(default=None, description="Optional phone number")

    # --- Custom validators -------------------------------------------------

    @field_validator("username")
    @classmethod
    def username_min_length(cls, value: str) -> str:
        """Ensure the username is at least 4 characters long."""
        if len(value) < 4:
            raise ValueError("username must be at least 4 characters long")
        return value

    @field_validator("password")
    @classmethod
    def password_min_length(cls, value: str) -> str:
        """Ensure the password is at least 8 characters long."""
        if len(value) < 8:
            raise ValueError("password must be at least 8 characters long")
        return value

    @field_validator("age")
    @classmethod
    def age_must_be_adult(cls, value: int) -> int:
        """Ensure the user is at least 18 years old."""
        if value < 18:
            raise ValueError("age must be 18 or greater")
        return value

    # NOTE: No custom validator needed for email - EmailStr validates format
    # automatically (e.g. "user@example.com" is valid, "not-an-email" is not).


# ===========================================================================
# 2. Address
# ---------------------------------------------------------------------------
# A simple model used as a nested field inside Employee.
# ===========================================================================
class Address(BaseModel):
    """A postal address. Used as a nested model inside Employee."""

    street: str = Field(..., description="Street name and number")
    city: str = Field(..., description="City name")
    state: str = Field(..., description="State or province")
    zip_code: str = Field(..., description="Postal / ZIP code")


# ===========================================================================
# 3. Employee
# ---------------------------------------------------------------------------
# Demonstrates: NESTED MODEL VALIDATION (Address inside Employee)
# and a custom validator for salary.
# ===========================================================================
class Employee(BaseModel):
    """An employee record that contains a nested Address."""

    id: int = Field(..., description="Unique employee ID")
    name: str = Field(..., description="Full name of the employee")
    salary: float = Field(..., description="Monthly salary, must be > 0")
    department: str = Field(..., description="Department name")

    # Nested model: Pydantic will validate the Address fields automatically.
    address: Address = Field(..., description="Employee's home address")

    @field_validator("salary")
    @classmethod
    def salary_must_be_positive(cls, value: float) -> float:
        """Ensure the salary is greater than zero."""
        if value <= 0:
            raise ValueError("salary must be greater than 0")
        return value


# ===========================================================================
# 4. Product
# ---------------------------------------------------------------------------
# Demonstrates: custom validators with numeric rules (price > 0, stock >= 0).
# ===========================================================================
class Product(BaseModel):
    """A product available in the store."""

    id: int = Field(..., description="Unique product ID")
    name: str = Field(..., description="Product name")
    price: float = Field(..., description="Price per unit, must be > 0")
    stock: int = Field(..., description="Units in stock, must be >= 0")

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, value: float) -> float:
        """Ensure the price is greater than zero."""
        if value <= 0:
            raise ValueError("price must be greater than 0")
        return value

    @field_validator("stock")
    @classmethod
    def stock_must_be_non_negative(cls, value: int) -> int:
        """Ensure the stock is zero or a positive number."""
        if value < 0:
            raise ValueError("stock cannot be negative")
        return value


# ===========================================================================
# Demonstrations
# ---------------------------------------------------------------------------
# Run this file directly (python models.py) to see each concept in action.
# ===========================================================================
def main() -> None:
    print("=" * 60)
    print("PYDANTIC v2 VALIDATION DEMONSTRATIONS")
    print("=" * 60)

    # ------------------------------------------------------------------
    # 1. Valid User
    # ------------------------------------------------------------------
    print("\n[1] VALID USER")
    print("-" * 60)
    try:
        valid_user = UserCreate(
            username="alice99",         # >= 4 chars  -> OK
            email="alice@example.com",  # valid email -> OK
            password="securePass1",     # >= 8 chars  -> OK
            age=25,                     # >= 18       -> OK
            # phone is OPTIONAL -> skipped on purpose, defaults to None
        )
        print("✅ User created successfully:")
        print(f"   username : {valid_user.username}")
        print(f"   email    : {valid_user.email}")
        print(f"   age      : {valid_user.age}")
        print(f"   phone    : {valid_user.phone}  (default, not provided)")
    except ValidationError as err:
        print("❌ Unexpected error:")
        print(err)

    # ------------------------------------------------------------------
    # 2. Invalid User (multiple rules broken at once)
    # ------------------------------------------------------------------
    print("\n[2] INVALID USER (bad username, short password, under 18)")
    print("-" * 60)
    try:
        UserCreate(
            username="ab",            # too short   (< 4)
            email="not-an-email",     # bad email format
            password="123",           # too short   (< 8)
            age=15,                   # under 18
        )
    except ValidationError as err:
        # Pydantic collects ALL errors, not just the first one.
        print("❌ Validation failed with the following errors:\n")
        for error in err.errors():
            print(f"   - field : {error.get('loc')}")
            print(f"     reason: {error.get('msg')}")

    # ------------------------------------------------------------------
    # 3. Valid Product
    # ------------------------------------------------------------------
    print("\n[3] VALID PRODUCT")
    print("-" * 60)
    try:
        valid_product = Product(
            id=101,
            name="Wireless Mouse",
            price=799.50,   # > 0 -> OK
            stock=50,       # >= 0 -> OK
        )
        print("✅ Product created successfully:")
        print(f"   id    : {valid_product.id}")
        print(f"   name  : {valid_product.name}")
        print(f"   price : {valid_product.price}")
        print(f"   stock : {valid_product.stock}")
    except ValidationError as err:
        print("❌ Unexpected error:")
        print(err)

    # ------------------------------------------------------------------
    # 4. Invalid Product (negative price and negative stock)
    # ------------------------------------------------------------------
    print("\n[4] INVALID PRODUCT (price <= 0 and stock < 0)")
    print("-" * 60)
    try:
        Product(
            id=102,
            name="Broken Item",
            price=-10,   # <= 0 -> invalid
            stock=-5,    # < 0  -> invalid
        )
    except ValidationError as err:
        print("❌ Validation failed with the following errors:\n")
        for error in err.errors():
            print(f"   - field : {error.get('loc')}")
            print(f"     reason: {error.get('msg')}")

    # ------------------------------------------------------------------
    # 5. Nested Employee (Address validated inside Employee)
    # ------------------------------------------------------------------
    print("\n[5] NESTED EMPLOYEE (with nested Address)")
    print("-" * 60)
    try:
        employee = Employee(
            id=1,
            name="Rahul Sharma",
            salary=55000.0,
            department="Engineering",
            address={
                # Passed as a plain dict - Pydantic converts it to Address.
                "street": "12 Marine Drive",
                "city": "Mumbai",
                "state": "Maharashtra",
                "zip_code": "400020",
            },
        )
        print("✅ Employee created successfully:")
        print(f"   id         : {employee.id}")
        print(f"   name       : {employee.name}")
        print(f"   salary     : {employee.salary}")
        print(f"   department : {employee.department}")
        # address is a full Address object thanks to nested validation
        print(f"   address    : {employee.address.street}, "
              f"{employee.address.city}, {employee.address.state} - "
              f"{employee.address.zip_code}")
        print(f"   (type of address field: {type(employee.address).__name__})")
    except ValidationError as err:
        print("❌ Validation failed:")
        print(err)

    # ------------------------------------------------------------------
    # 6. Type Coercion example
    # ------------------------------------------------------------------
    print("\n[6] TYPE COERCION (string values auto-converted to numbers)")
    print("-" * 60)
    try:
        # The client sends numbers as STRINGS - Pydantic converts them.
        coerced_product = Product(
            id="200",      # str "200"  -> int 200
            name="Notebook",
            price="49.99",  # str "49.99" -> float 49.99
            stock="100",   # str "100"  -> int 100
        )
        print("✅ Values were automatically converted:")
        print(f"   id    : {coerced_product.id!r}  "
              f"(type: {type(coerced_product.id).__name__})")
        print(f"   price : {coerced_product.price!r}  "
              f"(type: {type(coerced_product.price).__name__})")
        print(f"   stock : {coerced_product.stock!r}  "
              f"(type: {type(coerced_product.stock).__name__})")
    except ValidationError as err:
        print("❌ Validation failed:")
        print(err)

    # ------------------------------------------------------------------
    # 7. ValidationError handling with a non-coercible value
    # ------------------------------------------------------------------
    print("\n[7] VALIDATION ERROR HANDLING (cannot coerce 'abc' to int)")
    print("-" * 60)
    try:
        # "abc" is a string that cannot become a number -> error.
        Product(
            id=300,
            name="Fail Example",
            price="not-a-number",   # cannot be converted to float
            stock=10,
        )
    except ValidationError as err:
        print("❌ Caught a ValidationError (as expected):\n")
        for error in err.errors():
            print(f"   - type  : {error.get('type')}")
            print(f"     loc   : {error.get('loc')}")
            print(f"     msg   : {error.get('msg')}")
            print(f"     input : {error.get('input')!r}")

    print("\n" + "=" * 60)
    print("ALL DEMONSTRATIONS COMPLETE.")
    print("=" * 60)


# Standard Python idiom: run main() only when this file is executed directly.
if __name__ == "__main__":
    main()
