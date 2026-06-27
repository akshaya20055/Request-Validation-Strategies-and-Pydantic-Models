# Request Validation in REST APIs

> **Topic:** Schema Validation with Pydantic v2 and FastAPI
> **Audience:** Beginners learning backend development
> **Python version:** 3.12+
> **Frameworks:** FastAPI + Pydantic v2

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Schema Validation Concept](#2-schema-validation-concept)
3. [Pydantic Features](#3-pydantic-features)
4. [Manual Validation vs Schema Validation](#4-manual-validation-vs-schema-validation)
5. [FastAPI 422 Validation Error](#5-fastapi-422-validation-error)
6. [Core Benefits](#6-core-benefits)
7. [Conclusion](#7-conclusion)

---

## 1. Introduction

### What is request validation?

When a client (browser, mobile app, or another server) sends data to a REST API,
that data is called a **request**. The data inside the request is called the
**payload** or **body**.

**Request validation** is the process of checking that this incoming data is
correct, complete, and safe **before** the API does any real work with it.

For example, if an API expects a user's `age` to be a number, but the client
sends the text `"abc"`, validation catches the problem immediately and returns a
clear error — instead of letting the broken data travel deeper into the program.

### Why is request validation important in REST APIs?

| Reason | Explanation |
| --- | --- |
| **Trust** | APIs receive data from untrusted clients. We must never trust raw input. |
| **Safety** | Bad data can crash the server, corrupt a database, or create security holes. |
| **Reliability** | Valid data leads to predictable, stable behavior. |
| **Clarity** | Good validation returns helpful error messages so developers can fix mistakes fast. |
| **Documentation** | A validation schema also describes exactly what the API expects. |

> **Golden rule of backend development:** *Never trust user input.* Validate it first.

---

## 2. Schema Validation Concept

### What is a schema?

A **schema** is a formal description of what valid data looks like. It defines:

- which fields are **required** and which are **optional**,
- the **data type** of each field (string, integer, boolean, etc.),
- the **rules** each field must follow (length, range, format),
- the **structure** of nested objects (an address inside a user).

Instead of writing dozens of `if` statements to check data by hand, we declare a
schema once, and a library (like **Pydantic**) automatically checks every request
against it.

### What problems does schema validation prevent?

| Problem | How schema validation prevents it |
| --- | --- |
| **Invalid user input** | Wrong types or bad formats are rejected before business logic runs. |
| **Missing required fields** | Required fields are enforced by the schema definition itself. |
| **Incorrect data types** | Pydantic checks types and either converts or rejects them. |
| **Malformed JSON** | FastAPI refuses to parse JSON that is not valid. |
| **Runtime errors / unexpected exceptions** | Bad data never reaches the code that could crash on it. |
| **Data corruption** | Only clean, valid data reaches the database. |
| **Injection risks** | Strict typing and length limits reduce the surface for injection attacks. |
| **Business rule violations** | Custom validators enforce rules like "age must be 18+". |

### Fail-fast behavior

Schema validation follows a **fail-fast** philosophy. If the data is wrong, the
API stops **immediately** and returns an error. It does *not* try to continue with
broken data.

```
Client sends bad data
        │
        ▼
   ┌─────────────────────┐
   │  FastAPI + Pydantic │   ◄── Validation happens HERE
   │     validates it    │
   └─────────────────────┘
        │           │
   Valid?           Invalid?
        │           │
        ▼           ▼
   Run business   Return 422 error
   logic          (never touches business logic)
```

Because validation happens **before** business logic, the dangerous bugs and
security issues listed above are stopped at the door.

---

## 3. Pydantic Features

**Pydantic** is the most popular data-validation library in Python. FastAPI uses
it under the hood. Below are its most important features.

### A. Type Coercion

Pydantic can **automatically convert** a value from one type to a safe compatible
type when it makes sense.

#### Example

```python
from pydantic import BaseModel

class Person(BaseModel):
    name: str
    age: int

# The client sends age as a STRING "21"
p = Person(name="Amit", age="21")

print(p.age)          # 21            <- it became an int
print(type(p.age))    # <class 'int'> <- automatically converted
```

**What happened?** The client sent `age="21"` (a string). Pydantic saw that `age`
must be an `int`, recognized that `"21"` is a valid number, and **converted it
automatically**. This is called **type coercion**.

> If the string cannot be a number (for example `"abc"`), Pydantic will *not*
> guess — it returns a clear validation error instead.

---

### B. Required vs Optional Fields

In Pydantic, a field is **required** if it has no default value. It is
**optional** if it has a default value (often `None`).

```python
from typing import Optional
from pydantic import BaseModel, Field

class Product(BaseModel):
    # REQUIRED — no default value, the client MUST send it
    name: str

    # REQUIRED — using Field(..., ...) where "..." means "required"
    price: float = Field(..., gt=0, description="Must be greater than 0")

    # OPTIONAL — has a default value, the client MAY skip it
    in_stock: bool = True

    # OPTIONAL — defaults to None
    description: Optional[str] = None
```

| Field | Required? | Default | Why |
| --- | --- | --- | --- |
| `name` | ✅ Yes | — | No default value given. |
| `price` | ✅ Yes | — | `...` means "required". |
| `in_stock` | ❌ No | `True` | Has a default value. |
| `description` | ❌ No | `None` | `Optional` + default `None`. |

#### How default values work

```python
p = Product(name="Pen", price=1.50)
print(p.in_stock)      # True   (default was used)
print(p.description)   # None   (default was used)
```

---

### C. Custom Validators

Sometimes the built-in type checks are not enough. We may need custom rules such
as "username must be at least 4 characters" or "age must be at least 18".

In Pydantic v2 we use the **`@field_validator`** decorator for this.

```python
from pydantic import BaseModel, EmailStr, field_validator

class UserCreate(BaseModel):
    username: str
    password: str
    age: int
    email: EmailStr

    # Validator 1: username minimum length
    @field_validator("username")
    @classmethod
    def username_must_be_long(cls, value: str) -> str:
        if len(value) < 4:
            raise ValueError("username must be at least 4 characters")
        return value

    # Validator 2: password minimum length
    @field_validator("password")
    @classmethod
    def password_must_be_long(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError("password must be at least 8 characters")
        return value

    # Validator 3: age must be at least 18
    @field_validator("age")
    @classmethod
    def age_must_be_adult(cls, value: int) -> int:
        if value < 18:
            raise ValueError("age must be 18 or greater")
        return value
```

#### How do validators work?

1. Pydantic first checks the **type** of the value (e.g. is it an `int`?).
2. If the type is OK, Pydantic calls our **custom validator function**.
3. The validator receives the value, checks our custom rule, and either:
   - **returns** the value (valid ✅), or
   - **raises a `ValueError`** (invalid ❌ → becomes part of the error response).
4. `email` uses `EmailStr`, which is a built-in validator that checks for a valid
   email format automatically — no custom code needed.

> The `@classmethod` decorator is required because Pydantic passes the model
> class (`cls`) as the first argument.

---

### D. Nested Models

A model can contain **another model** as a field. This is how we model real-world
hierarchies like "a user has an address".

```python
from pydantic import BaseModel

# Inner (nested) model
class Address(BaseModel):
    street: str
    city: str
    state: str
    zip_code: str

# Outer model that USES the inner model
class User(BaseModel):
    name: str
    age: int
    email: str
    address: Address          # <-- nested model here
```

#### How nested validation works

Pydantic validates **from the inside out**. First it validates the inner
`Address`, then it validates the outer `User`. If any field at any level is
invalid, you get a precise error pointing to the exact location.

```python
user = User(
    name="Sara",
    age=25,
    email="sara@example.com",
    address={
        "street": "123 MG Road",
        "city": "Pune",
        "state": "MH",
        "zip_code": "411001"
    },
)

print(user.address.city)   # Pune
print(type(user.address))  # <class 'Address'>
```

Notice that we passed `address` as a plain `dict`. Pydantic automatically
converted it into an `Address` object — another example of how convenient
schema validation is.

---

## 4. Manual Validation vs Schema Validation

There are two ways to validate input:

- **Manual validation** — writing `if` statements by hand.
- **Schema validation** — declaring rules once and letting a library enforce them.

### Comparison table

| Criteria | Manual Validation (`if`) | Schema Validation (Pydantic) |
| --- | --- | --- |
| **Readability** | Poor — long chains of `if` statements hide the intent. | Excellent — the schema reads like a data description. |
| **Boilerplate** | High — lots of repetitive checking code. | Low — declare rules once, done. |
| **Security** | Inconsistent — easy to forget a check. | Consistent — every field is checked by default. |
| **Maintainability** | Hard — changes mean editing many `if` blocks. | Easy — change the schema in one place. |
| **Reusability** | Low — logic is copy-pasted everywhere. | High — one model can be reused in many routes. |
| **Error handling** | Manual — you must build error messages yourself. | Automatic — structured, consistent error responses. |
| **Automatic documentation** | None. | Yes — generates OpenAPI / Swagger docs for free. |
| **Scalability** | Poor — grows messy as the project grows. | Excellent — scales cleanly with large APIs. |
| **Performance** | Sometimes slightly faster for trivial checks. | Very fast (validated in optimized Rust core in v2). |

### Tradeoffs explained

- **Manual validation** gives you total control and can be marginally faster for a
  single tiny check, but it does **not scale**. As fields and rules multiply, the
  `if` statements become a tangled, error-prone mess that is easy to get wrong.
- **Schema validation** asks you to learn a small amount of syntax up front, but
  it then gives you validation, error handling, type conversion, and
  documentation **for free**. For real APIs, this is almost always the better
  tradeoff.

#### Side-by-side example

```python
# ❌ MANUAL — verbose, easy to forget a check, no docs
def create_user(data):
    if "username" not in data:
        return {"error": "username required"}
    if len(data["username"]) < 4:
        return {"error": "username too short"}
    if "age" not in data:
        return {"error": "age required"}
    if not isinstance(data["age"], int):
        return {"error": "age must be int"}
    if data["age"] < 18:
        return {"error": "must be 18+"}
    # ... and so on for every single field
    save_user(data)


# ✅ SCHEMA — clean, safe, self-documenting
class UserCreate(BaseModel):
    username: str = Field(min_length=4)
    age: int = Field(ge=18)

@app.post("/users")
def create_user(user: UserCreate):   # FastAPI validates automatically
    save_user(user)
```

---

## 5. FastAPI 422 Validation Error

### What does HTTP 422 mean?

**HTTP 422 Unprocessable Entity** is the status code FastAPI returns when:

- the request body **is** valid JSON, **but**
- the data inside it **fails validation**.

> Note the difference from **400 Bad Request** (used for malformed or missing
> JSON) and **422** (used for structurally valid JSON whose contents are invalid).
> FastAPI uses **422** for all validation failures.

### Invalid request example

Suppose the API expects `age` to be an integer, but the client sends a string:

```json
{
  "name": "John",
  "age": "abc"
}
```

### FastAPI's validation response

FastAPI automatically returns a **422** response with a structured `detail` list:

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["body", "age"],
      "msg": "Input should be a valid integer",
      "input": "abc"
    }
  ]
}
```

### Understanding each field in the error

| Field | Meaning |
| --- | --- |
| **`detail`** | A list of all validation errors found (there can be more than one). |
| **`type`** | The machine-readable error code, e.g. `int_parsing`, `string_too_short`, `missing`. |
| **`loc`** | The **location** of the error — the path to the bad field. `["body", "age"]` means "in the request body, the `age` field". |
| **`msg`** | A human-readable message explaining what went wrong. |
| **`input`** | The actual value the client sent, so the developer can see exactly what failed. |

> A realistic Pydantic v2 response also includes a `"url"` field linking to the
> Pydantic docs for that error type. It is omitted above for brevity.

This structured format is **huge** for client developers: they can programmatically
read `loc` to highlight the exact field in a form, and show `msg` to the user.

---

## 6. Core Benefits

| Benefit | What it means |
| --- | --- |
| **Fail-fast behavior** | Bad input is rejected immediately — it never reaches business logic. |
| **Self-documentation** | The schema itself documents what the API expects. |
| **Automatic OpenAPI schema generation** | FastAPI turns your models into Swagger / ReDoc pages automatically. |
| **Automatic JSON Schema generation** | Pydantic produces a standard JSON Schema usable by any tool. |
| **Cleaner code** | No long chains of `if` statements — just a clean model. |
| **Better maintainability** | Change a rule in one place; it applies everywhere. |
| **Better security** | Every field is type-checked and rule-checked by default. |
| **Reusable validation** | One model can be reused across many endpoints and services. |
| **Better developer experience** | IDE autocompletion, type hints, and clear errors make development faster and more pleasant. |

---

## 7. Conclusion

**Schema validation is the modern, professional way to validate API input.**

Compared to manual `if`-based validation, schema validation with Pydantic:

- ✅ requires **far less code** (declare rules once, not dozens of `if`s),
- ✅ is **safer** because every field is checked consistently,
- ✅ gives **structured, automatic error messages** (the 422 `detail` response),
- ✅ produces **free documentation** (OpenAPI / Swagger / JSON Schema),
- ✅ is **easier to maintain and reuse** as the project grows,
- ✅ **fails fast**, stopping bad data before it can do any harm,
- ✅ improves the **developer experience** with types, autocompletion, and clarity.

In short: writing manual `if` checks for every field is slow, repetitive, and
error-prone. Declaring a Pydantic schema is faster, safer, cleaner, and more
professional — which is why FastAPI and Pydantic have become the standard choice
for modern Python APIs.
