# Social Media Platform

A Twitter/Instagram-like social media application built with **FastAPI** and **React**. Features posts, comments, likes, follows, and user profiles.

## Features

- 📝 **Posts** - Create, edit, delete posts with images
- 💬 **Comments** - Nested comment threads
- ❤️ **Likes** - Like/unlike posts
- 👥 **Follow System** - Follow/unfollow users
- 🔔 **Notifications** - Real-time notifications
- 👤 **User Profiles** - Customizable profiles with bio
- 📰 **News Feed** - Posts from followed users
- 🔍 **Explore** - Discover new posts and users

## Tech Stack

### Backend
- **FastAPI** - Python async framework
- **SQLAlchemy** - Async ORM
- **SQLite** - Database
- **JWT** - Authentication

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Query** - Data fetching

## API Endpoints

### Auth
- `POST /api/auth/register` - Register with username
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Current user

### Users
- `GET /api/users/{username}` - Get profile
- `PUT /api/users/me` - Update profile
- `POST /api/users/{username}/follow` - Follow user
- `DELETE /api/users/{username}/follow` - Unfollow
- `GET /api/users/{username}/followers` - Get followers
- `GET /api/users/{username}/following` - Get following

### Posts
- `GET /api/posts/feed` - Get feed (auth required)
- `GET /api/posts/explore` - Public feed
- `GET /api/posts/user/{username}` - User's posts
- `GET /api/posts/{id}` - Get post
- `POST /api/posts/` - Create post
- `DELETE /api/posts/{id}` - Delete post
- `POST /api/posts/{id}/like` - Like post
- `DELETE /api/posts/{id}/like` - Unlike post

### Comments
- `GET /api/posts/{id}/comments` - Get comments
- `POST /api/posts/{id}/comments` - Add comment

## Getting Started

```bash
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Author

**Vivek Shukla** - Full Stack Developer
