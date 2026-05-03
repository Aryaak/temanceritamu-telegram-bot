from sqlalchemy import Column, BigInteger, String, Boolean, DateTime, Enum, ForeignKey, Integer
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime
import enum
import uuid

class Base(DeclarativeBase):
    pass

class UserStatus(enum.Enum):
    IDLE = "idle"
    SEARCHING = "searching"
    CHATTING = "chatting"

class GroupStatus(enum.Enum):
    OPEN = "open"
    CLOSED = "closed"

class User(Base):
    __tablename__ = "users"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    telegram_id = Column(BigInteger, unique=True, nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    bio = Column(String(100), nullable=True)
    status = Column(Enum(UserStatus), default=UserStatus.IDLE)
    is_admin = Column(Boolean, default=False)
    exp = Column(Integer, default=0, nullable=False)
    streak_count = Column(Integer, default=0, nullable=False)
    last_active_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    group_memberships = relationship("GroupMember", back_populates="user")

class Match(Base):
    __tablename__ = "matches"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_a_uuid = Column(String(36), ForeignKey("users.uuid"), nullable=False)
    user_b_uuid = Column(String(36), ForeignKey("users.uuid"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)

class Group(Base):
    __tablename__ = "groups"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    admin_uuid = Column(String(36), ForeignKey("users.uuid"), nullable=False)
    name = Column(String(100), nullable=False)
    status = Column(Enum(GroupStatus), default=GroupStatus.OPEN)
    created_at = Column(DateTime, default=datetime.utcnow)

    members = relationship("GroupMember", back_populates="group", cascade="all, delete-orphan")

class GroupMember(Base):
    __tablename__ = "group_members"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_uuid = Column(String(36), ForeignKey("groups.uuid"), nullable=False)
    user_uuid = Column(String(36), ForeignKey("users.uuid"), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)

    group = relationship("Group", back_populates="members")
    user = relationship("User", back_populates="group_memberships")
