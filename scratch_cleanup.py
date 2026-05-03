import asyncio
from database.database import async_session
from sqlalchemy.future import select
from sqlalchemy import delete, func
from database.models import GroupMember, Group

async def cleanup():
    async with async_session() as session:
        # Find users with multiple group memberships
        result = await session.execute(
            select(GroupMember.user_uuid, func.count(GroupMember.uuid))
            .group_by(GroupMember.user_uuid)
            .having(func.count(GroupMember.uuid) > 1)
        )
        duplicates = result.all()
        
        for user_uuid, count in duplicates:
            print(f"User {user_uuid} is in {count} groups! Cleaning up...")
            
            # Get all memberships for this user
            mem_res = await session.execute(select(GroupMember).where(GroupMember.user_uuid == user_uuid))
            memberships = mem_res.scalars().all()
            
            # Keep the newest one, delete the rest
            memberships_to_delete = sorted(memberships, key=lambda x: x.joined_at)[:-1]
            for m in memberships_to_delete:
                await session.delete(m)
                
            # Also cleanup groups where this user is admin but has no members left
            # (We will just delete empty groups later)
            
        await session.commit()
        
        # Cleanup empty groups
        all_groups = await session.execute(select(Group))
        for g in all_groups.scalars().all():
            m_res = await session.execute(select(func.count(GroupMember.uuid)).where(GroupMember.group_uuid == g.uuid))
            count = m_res.scalar()
            if count == 0:
                print(f"Deleting empty group {g.uuid}")
                await session.delete(g)
                
        await session.commit()
        print("Cleanup done!")

if __name__ == "__main__":
    asyncio.run(cleanup())
