# Request Validation Strategies & Pydantic Models

## 📌 Overview

This project demonstrates how **Pydantic** performs request validation in Python and FastAPI applications. It explains why schema-based validation is preferred over manual validation and showcases features such as type coercion, required vs optional fields, custom validators, nested models, and validation error handling.

This project was developed as part of a **FastAPI REST Internship – Task 3**.

---

## 🚀 Features

* ✅ Schema-based request validation
* ✅ Type coercion (automatic type conversion)
* ✅ Required and optional fields
* ✅ Custom field validators
* ✅ Nested Pydantic models
* ✅ Validation error handling
* ✅ FastAPI 422 validation error example
* ✅ Comparison of manual vs schema validation

---

## 🛠️ Technologies Used

* Python 3.12+
* Pydantic v2
* FastAPI
* Email Validator

---

## 📂 Project Structure

```text
Request-Validation-Strategies-and-Pydantic-Models/
│── 03_validation.md
│── models.py
│── README.md
```

---

## ▶️ Installation

Clone the repository:

```bash
git clone https://github.com/akshaya20055/Request-Validation-Strategies-and-Pydantic-Models.git
```

Go to the project folder:

```bash
cd Request-Validation-Strategies-and-Pydantic-Models
```

Install dependencies:

```bash
pip install pydantic fastapi email-validator
```

---

## ▶️ Run the Project

```bash
python models.py
```

---

## 📖 What You Will Learn

* Why request validation is important
* How Pydantic validates incoming data
* Automatic type conversion
* Creating nested models
* Writing custom validators
* Understanding FastAPI's 422 Validation Error
* Benefits of schema-based validation

---

## 📸 Sample Output

The project demonstrates:

* Valid user creation
* Invalid user validation
* Type coercion
* Nested model validation
* ValidationError handling
* Product validation examples

---

## 📚 Files

### `03_validation.md`

Contains detailed documentation explaining:

* Request validation
* Schema validation
* Security benefits
* Manual vs schema validation
* FastAPI 422 errors
* Core advantages of Pydantic

### `models.py`

Contains runnable Pydantic models demonstrating:

* Type coercion
* Required vs optional fields
* Custom validators
* Nested models
* Validation examples

---

## 🎯 Learning Outcomes

After completing this project, you will understand how to:

* Build reliable request schemas
* Validate incoming API requests
* Reduce runtime errors
* Improve API security
* Write cleaner and maintainable backend code

---

## 👩‍💻 Author

**Avala Swarna Akshaya**

GitHub: https://github.com/akshaya20055

---

## ⭐ Acknowledgement

Developed as part of the **FastAPI REST Internship – Task 3** to demonstrate practical request validation techniques using Pydantic and FastAPI.
