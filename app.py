import re

from flask import Flask, redirect, render_template_string, request, url_for


app = Flask(__name__)

contacts = []
next_contact_id = 1

PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")


def validate_contact(name, phone, email):
    errors = []

    if not name:
        errors.append("Name is required.")
    if not PHONE_PATTERN.fullmatch(phone):
        errors.append("Phone must contain 7 to 15 digits and may start with '+'.")
    if email and "@" not in email:
        errors.append("Email must contain '@'.")

    return errors


def find_contact(contact_id):
    return next((contact for contact in contacts if contact["id"] == contact_id), None)


INDEX_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Contact Manager</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; max-width: 900px; }
        form { margin-bottom: 24px; }
        input { padding: 8px; margin: 4px 8px 4px 0; }
        button { padding: 8px 12px; cursor: pointer; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
        .error { color: #b00020; }
        .actions form { display: inline; margin: 0; }
    </style>
</head>
<body>
    <h1>Contact Manager</h1>

    {% for error in errors %}
        <p class="error">{{ error }}</p>
    {% endfor %}

    <h2>Add Contact</h2>
    <form method="post" action="{{ url_for('home') }}">
        <input name="name" placeholder="Name" value="{{ form_data.name }}" required>
        <input name="phone" placeholder="Phone" value="{{ form_data.phone }}" required>
        <input name="email" type="email" placeholder="Email" value="{{ form_data.email }}">
        <button type="submit">Add Contact</button>
    </form>

    <h2>Search Contacts</h2>
    <form method="get" action="{{ url_for('home') }}">
        <input name="q" placeholder="Search name, phone or email" value="{{ query }}">
        <button type="submit">Search</button>
        {% if query %}
            <a href="{{ url_for('home') }}">Clear</a>
        {% endif %}
    </form>

    <h2>Contacts</h2>
    {% if displayed_contacts %}
        <table>
            <thead>
                <tr><th>Name</th><th>Phone</th><th>Email</th><th>Actions</th></tr>
            </thead>
            <tbody>
                {% for contact in displayed_contacts %}
                    <tr>
                        <td>{{ contact.name }}</td>
                        <td>{{ contact.phone }}</td>
                        <td>{{ contact.email }}</td>
                        <td class="actions">
                            <a href="{{ url_for('edit_contact', contact_id=contact.id) }}">Edit</a>
                            <form method="post" action="{{ url_for('delete_contact', contact_id=contact.id) }}">
                                <button type="submit" onclick="return confirm('Delete this contact?')">Delete</button>
                            </form>
                        </td>
                    </tr>
                {% endfor %}
            </tbody>
        </table>
    {% else %}
        <p>No contacts found.</p>
    {% endif %}
</body>
</html>
"""


EDIT_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Edit Contact</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; max-width: 600px; }
        input { display: block; padding: 8px; margin: 8px 0; width: 100%; }
        button { padding: 8px 12px; cursor: pointer; }
        .error { color: #b00020; }
    </style>
</head>
<body>
    <h1>Edit Contact</h1>
    {% for error in errors %}
        <p class="error">{{ error }}</p>
    {% endfor %}
    <form method="post">
        <input name="name" placeholder="Name" value="{{ form_data.name }}" required>
        <input name="phone" placeholder="Phone" value="{{ form_data.phone }}" required>
        <input name="email" type="email" placeholder="Email" value="{{ form_data.email }}">
        <button type="submit">Save Changes</button>
        <a href="{{ url_for('home') }}">Cancel</a>
    </form>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    global next_contact_id

    errors = []
    form_data = {"name": "", "phone": "", "email": ""}

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "email": request.form.get("email", "").strip(),
        }
        errors = validate_contact(**form_data)

        if not errors:
            contacts.append({"id": next_contact_id, **form_data})
            next_contact_id += 1
            return redirect(url_for("home"))

    query = request.args.get("q", "").strip().lower()
    displayed_contacts = contacts
    if query:
        displayed_contacts = [
            contact
            for contact in contacts
            if query in contact["name"].lower()
            or query in contact["phone"].lower()
            or query in contact["email"].lower()
        ]

    return render_template_string(
        INDEX_TEMPLATE,
        errors=errors,
        form_data=form_data,
        query=query,
        displayed_contacts=displayed_contacts,
    )


@app.route("/edit/<int:contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):
    contact = find_contact(contact_id)
    if contact is None:
        return "Contact not found.", 404

    errors = []
    form_data = contact

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "email": request.form.get("email", "").strip(),
        }
        errors = validate_contact(**form_data)

        if not errors:
            contact.update(form_data)
            return redirect(url_for("home"))

    return render_template_string(
        EDIT_TEMPLATE,
        errors=errors,
        form_data=form_data,
    )


@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete_contact(contact_id):
    contact = find_contact(contact_id)
    if contact is None:
        return "Contact not found.", 404

    contacts.remove(contact)
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
