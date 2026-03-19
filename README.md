# Personal Blog

A full-featured personal blogging platform built with Django. Write posts, organize content with categories and tags, engage readers with comments, and let users sign in with Google or GitHub.

---

## What It Does

This project is a complete blogging application where:

- **Visitors** browse posts, search, filter by category or tag, read full articles, and leave comments.
- **Authors** log in (via username/password or social login), create and manage their own posts, and see a personal dashboard.
- **You** manage everything through Django Admin: approve comments, feature posts, handle contact messages, and configure OAuth.

It’s intended as a portfolio project and a solid base for a personal blog or small publication.

---

## Features

### Content & Discovery

- **Blog posts** with title, content, cover image, category, tags, and featured flag
- **Featured posts** section on the home page
- **Categories and tags** for browsing and filtering
- **Search** across post titles and content
- **Related posts** on each article
- **View counter** for each post
- **Social sharing** buttons (Facebook, Twitter/X, LinkedIn, copy link)

### User System

- **Username/password login** with “Remember me” session persistence
- **Google OAuth** – sign in with a Google account
- **GitHub OAuth** – sign in with a GitHub account
- **User profiles** showing an author’s posts
- **Dashboard** for logged-in users to manage their posts
- **Author-only editing** – only the post author (or a superuser) can edit or delete a post

### Engagement

- **Comments** with name, email, and message
- **Comment moderation** – comments require admin approval before appearing
- **Contact form** for site visitors to send messages
- **Newsletter subscribers** – emails stored in admin; optional “email all subscribers” action for new posts

### Admin

- Full Django Admin for posts, categories, tags, comments, contact messages, and subscribers
- Mark comments as approved
- Mark contact messages as read
- Feature posts on the home page
- Social application configuration for Google and GitHub OAuth

---

## Tech Stack

- **Backend:** Django 5.2
- **Database:** SQLite (replaceable with PostgreSQL for production)
- **Auth:** Django built-in + django-allauth (Google, GitHub)
- **Frontend:** Bootstrap 5, Bootstrap Icons, custom CSS
- **Images:** Pillow for uploads
- **Email:** Gmail SMTP (configurable via environment variables)

---

## Project Structure

```
blog/
├── blog/                 # Main app
│   ├── models.py         # BlogPost, Category, Tag, Comment, ContactMessage, Subscriber
│   ├── views.py          # All page and form handlers
│   ├── urls.py           # URL routing
│   ├── forms.py          # Forms for posts, comments, contact, login
│   ├── adapters.py       # Custom allauth adapter (username from email)
│   ├── templates/        # HTML templates
│   └── static/           # CSS, JS, images
├── blogproject/          # Django project config
│   ├── settings.py
│   └── urls.py
├── manage.py
├── requirements.txt
├── .env.example          # Template for environment variables (no secrets)
└── README.md
```

---

## Setup & Run

### 1. Clone and create a virtual environment

```bash
git clone <your-repo-url>
cd blog
python -m venv env
# Windows:
env\Scripts\activate
# macOS/Linux:
source env/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` and set:

- **SECRET_KEY** – required. Generate one with:
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```
- **EMAIL_HOST_USER** – your Gmail address (for password reset and admin newsletter emails)
- **EMAIL_HOST_PASSWORD** – Gmail App Password ([create one here](https://myaccount.google.com/apppasswords))

Never commit `.env` – it is ignored by Git.

### 4. Database and migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## OAuth (Google & GitHub)

To enable “Sign in with Google” and “Sign in with GitHub”:

1. In Django Admin, go to **Sites** and set the domain to match your URL (e.g. `127.0.0.1:8000` for local dev).
2. Go to **Social applications** and add:
   - **Google:** Client ID and Secret from [Google Cloud Console](https://console.cloud.google.com/apis/credentials). Add `http://127.0.0.1:8000/accounts/google/login/callback/` as an authorized redirect URI.
   - **GitHub:** Client ID and Secret from [GitHub Developer Settings](https://github.com/settings/developers). Set callback URL to `http://127.0.0.1:8000/accounts/github/login/callback/`.
3. Assign your Site to each social application.

---

## Main URLs

| URL | Description |
|-----|-------------|
| `/` | Landing page (login form) |
| `/blog/` | Blog home (all posts) |
| `/post/<slug>/` | Single post |
| `/post/new/` | Create post (login required) |
| `/category/<slug>/` | Posts by category |
| `/tag/<slug>/` | Posts by tag |
| `/search/` | Search posts |
| `/login/` | Sign in |
| `/contact/` | Contact form |
| `/dashboard/` | User dashboard (login required) |
| `/admin/` | Django Admin |

---

## Security Notes

- Credentials live in `.env`, which is in `.gitignore`.
- `SECRET_KEY` is loaded from the environment.
- `.env.example` contains only placeholder values and is safe to commit.

---

## License

MIT (or your preferred license).

---

## Author

Built as a Django learning and portfolio project. Feel free to fork, extend, or use it as a starting point for your own blog.
