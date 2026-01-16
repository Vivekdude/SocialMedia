from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models import User, Post, Comment, post_likes, followers
from app.schemas import PostCreate, PostResponse, CommentCreate, CommentResponse
from app.services.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/posts", tags=["posts"])


def post_to_response(post: Post, current_user: User = None) -> PostResponse:
    likes_count = len(post.liked_by)
    comments_count = len(post.comments)
    is_liked = current_user in post.liked_by if current_user else False

    return PostResponse(
        id=post.id,
        content=post.content,
        image_url=post.image_url,
        author=post.author,
        likes_count=likes_count,
        comments_count=comments_count,
        is_liked=is_liked,
        created_at=post.created_at,
    )


@router.get("/feed", response_model=list[PostResponse])
async def get_feed(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get posts from followed users and self."""
    # Get list of followed user IDs
    following_ids = await db.execute(
        select(followers.c.followed_id).where(followers.c.follower_id == current_user.id)
    )
    following_list = [row[0] for row in following_ids.fetchall()]
    following_list.append(current_user.id)

    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author), selectinload(Post.liked_by), selectinload(Post.comments))
        .where(Post.author_id.in_(following_list))
        .order_by(Post.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    posts = result.scalars().all()
    return [post_to_response(post, current_user) for post in posts]


@router.get("/explore", response_model=list[PostResponse])
async def explore_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all posts (public feed)."""
    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author), selectinload(Post.liked_by), selectinload(Post.comments))
        .order_by(Post.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    posts = result.scalars().all()
    return [post_to_response(post, current_user) for post in posts]


@router.get("/user/{username}", response_model=list[PostResponse])
async def get_user_posts(
    username: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    """Get posts by a specific user."""
    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author), selectinload(Post.liked_by), selectinload(Post.comments))
        .join(User)
        .where(User.username == username)
        .order_by(Post.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    posts = result.scalars().all()
    return [post_to_response(post, current_user) for post in posts]


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    current_user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author), selectinload(Post.liked_by), selectinload(Post.comments))
        .where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post_to_response(post, current_user)


@router.post("/", response_model=PostResponse)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    post = Post(
        content=post_data.content,
        image_url=post_data.image_url,
        author_id=current_user.id,
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)

    result = await db.execute(
        select(Post)
        .options(selectinload(Post.author), selectinload(Post.liked_by), selectinload(Post.comments))
        .where(Post.id == post.id)
    )
    post = result.scalar_one()
    return post_to_response(post, current_user)


@router.delete("/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    await db.delete(post)
    await db.commit()
    return {"message": "Post deleted"}


@router.post("/{post_id}/like")
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Post).options(selectinload(Post.liked_by)).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if current_user in post.liked_by:
        raise HTTPException(status_code=400, detail="Already liked")

    post.liked_by.append(current_user)
    await db.commit()
    return {"message": "Post liked"}


@router.delete("/{post_id}/like")
async def unlike_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Post).options(selectinload(Post.liked_by)).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if current_user not in post.liked_by:
        raise HTTPException(status_code=400, detail="Not liked")

    post.liked_by.remove(current_user)
    await db.commit()
    return {"message": "Post unliked"}


# Comments
@router.get("/{post_id}/comments", response_model=list[CommentResponse])
async def get_comments(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.author))
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at.desc())
    )
    return result.scalars().all()


@router.post("/{post_id}/comments", response_model=CommentResponse)
async def create_comment(
    post_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Post not found")

    comment = Comment(
        content=comment_data.content,
        post_id=post_id,
        author_id=current_user.id,
        parent_id=comment_data.parent_id,
    )
    db.add(comment)
    await db.commit()

    result = await db.execute(
        select(Comment).options(selectinload(Comment.author)).where(Comment.id == comment.id)
    )
    return result.scalar_one()
