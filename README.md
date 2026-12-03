# University of Boumerdes - announcements website (Flask + PostgreSQL)

## How to run it on my PC (PyCharm)
1. Install PostgreSQL (it comes with pgAdmin). Remember the password you choose for the user `postgres`.
2. In pgAdmin create a database named `univdb`.
3. Right click `univdb` > Query Tool > open `database.sql` > Run (F5). Do this only once.
4. In `app.py`, put your postgres password in DB_PASSWORD.
5. Run `app.py` and open http://127.0.0.1:5000
6. Admin login: `admin` / `admin123`

## Photo on the home page
Save your photo as `static/img/hero.jpg` (replace the file if it exists).
