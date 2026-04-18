from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session

from models.user import User
from routers.auth import get_current_active_user, verify_pwd, get_pwd_hash
from database.db import get_db
from schemas.user import UserResponse, UserUpdate, ResetPassword, ResetPasswordResponse

router = APIRouter(prefix='/profile', tags=['User Profile'])



# Get the user info
@router.get('/', response_model=UserResponse)
def get_user(current_user: User = Depends(get_current_active_user)):
    # user = db.query(User).filter(User.id == current_user.id).first()
    # if not user:
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail='User not found'
    #     )
     
    return current_user


# Delete user endpoint
@router.delete('/', status_code=204)
def remove_user(user_password: str, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    # user = db.get(User.email, user_email)
    user = db.query(User).filter(User.id == current_user.id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User not found'
        )
    
    if user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Not authorized'
        )

    check_pwd = verify_pwd(user_password, current_user.password)
    if not check_pwd:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f'Wrong Credentials'
        )

    db.delete(user)
    db.commit()

    return



# Update user profile endpoint
@router.patch('/', response_model=UserUpdate, description='Update user info')
def update_profile(
    profile_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    user = db.get(User, current_user.id)

    # Check if the user exist
    if not user:
        raise HTTPException(
            status_code=404,
            detail='User not found'
        )
    
    # Check if the user is owned by the user
    if user.id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail='Not authorized'
        )
    
    update_data = profile_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)

    return user




# Change user password
@router.patch('/reset-pwd', response_model=ResetPasswordResponse, description='Reset user password')
def change_password(pwd: ResetPassword, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == current_user.id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User not found'
        )
    
    # Verify current password
    if not verify_pwd(pwd.current_pwd, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Wrong Credentials'
        )


    # Prevent using old password as new password
    if verify_pwd(pwd.new_pwd, user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'New password must be different from current password'
        )
    
    
    hashed_pwd = get_pwd_hash(pwd.new_pwd)

    user.password = hashed_pwd
    
    db.commit()
    db.refresh(user)
    
    return ResetPasswordResponse(msg="Password Changed", is_changed=True)

