from fastapi import UploadFile, Request
import aiofiles


async def asave(file: UploadFile, save_path, chunk_mb=10):
    async with aiofiles.open(save_path, "wb") as static_file:
        while True:
            chunk = await file.read(1024 * 1024 * chunk_mb)
            if not chunk:
                break
            await static_file.write(chunk)


def get_url(request: Request, subfolder: str, filename: str):
    return str(request.base_url) + f"static/{subfolder}/{filename}"
