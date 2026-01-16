from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models import User, Post, followers
from app.schemas import UserResponse, UserProfile, UserUpdate
from app.services.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{username}", response_model=UserProfile)
async def get_user_profile(
    username: str,
    current_user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(User).options(selectinload(User.following)).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Count followers
    followers_count = await db.scalar(
        select(func.count()).select_from(followers).where(followers.c.followed_id == user.id)
    )

    # Count following
    following_count = await db.scalar(
        select(func.count()).select_from(followers).where(followers.c.follower_id == user.id)
    )

    # Count posts
    posts_count = await db.scalar(
        select(func.count()).select_from(Post).where(Post.author_id == user.id)
    )

    # Check if current user follows this user
    is_following = False
    if current_user:
        is_following = await db.scalar(
            select(func.count()).select_from(followers)
            .where(followers.c.follower_id == current_user.id, followers.c.followed_id == user.id)
        ) > 0

    return UserProfile(
        **UserResponse.model_validate(user).model_dump(),
        followers_count=followers_count or 0,
        following_count=following_count or 0,
        posts_count=posts_count or 0,
        is_following=is_following,
    )


@router.put("/me", response_model=UserResponse)
async def update_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    for key, value in user_data.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.post("/{username}/follow")
async def follow_user(
    username: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(User).options(selectinload(User.followers_list)).where(User.username == username)
    )
    user_to_follow = result.scalar_one_or_none()
    if not user_to_follow:
        raise HTTPException(status_code=404, detail="User not found")

    if user_to_follow.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    # Check if already following
    if current_user in user_to_follow.followers_list:
        raise HTTPException(status_code=400, detail="Already following")

    user_to_follow.followers_list.append(current_user)
    await db.commit()
    return {"message": f"Now following {username}"}


@router.delete("/{username}/follow")
async def unfollow_user(
    username: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(User).options(selectinload(User.followers_list)).where(User.username == username)
    )
    user_to_unfollow = result.scalar_one_or_none()
    if not user_to_unfollow:
        raise HTTPException(status_code=404, detail="User not found")

    if current_user not in user_to_unfollow.followers_list:
        raise HTTPException(status_code=400, detail="Not following")

    user_to_unfollow.followers_list.remove(current_user)
    await db.commit()
    return {"message": f"Unfollowed {username}"}


@router.get("/{username}/followers", response_model=list[UserResponse])
async def get_followers(username: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).options(selectinload(User.followers_list)).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.followers_list


@router.get("/{username}/following", response_model=list[UserResponse])
async def get_following(username: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).options(selectinload(User.following)).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.following
