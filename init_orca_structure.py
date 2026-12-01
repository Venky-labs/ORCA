
from pathlib import Path

ROOT = Path.cwd()

# Directories to initialize
DIRECTORIES = [
    "backend/app/config",
    "backend/app/api/v1",
    "backend/app/modules/pfz",
    "backend/app/modules/marine",
    "backend/app/modules/dashboard",
    "backend/app/modules/chat",
    "backend/app/ingestion/sources",
    "backend/app/geospatial",
    "backend/app/ai/tools",
    "backend/app/infrastructure/database",
    "backend/app/infrastructure/cache",
    "backend/app/infrastructure/logging",
    "backend/app/middleware",
    "backend/app/utils",
    "backend/app/exceptions",
    "backend/workers",
    "backend/migrations",
    "backend/tests",
    "frontend",
    "storage",
    "tests",
    "docs",
]

# Files to initialize
FILES = [
    "backend/app/main.py",
    "backend/app/config/settings.py",
    "backend/app/config/logging_config.py",

    "backend/app/api/router.py",
    "backend/app/api/v1/pfz.py",
    "backend/app/api/v1/marine.py",
    "backend/app/api/v1/dashboard.py",
    "backend/app/api/v1/chat.py",

    "backend/app/modules/pfz/service.py",
    "backend/app/modules/pfz/repository.py",
    "backend/app/modules/pfz/models.py",
    "backend/app/modules/pfz/schemas.py",

    "backend/app/modules/marine/service.py",
    "backend/app/modules/marine/repository.py",
    "backend/app/modules/marine/models.py",
    "backend/app/modules/marine/schemas.py",

    "backend/app/modules/dashboard/service.py",
    "backend/app/modules/dashboard/schemas.py",

    "backend/app/modules/chat/service.py",
    "backend/app/modules/chat/schemas.py",

    "backend/app/ingestion/orchestrator.py",
    "backend/app/ingestion/scheduler.py",
    "backend/app/ingestion/validators.py",
    "backend/app/ingestion/normalizers.py",

    "backend/app/ingestion/sources/incois_pfz.py",
    "backend/app/ingestion/sources/incois_sst.py",
    "backend/app/ingestion/sources/incois_chl.py",

    "backend/app/geospatial/spatial_queries.py",
    "backend/app/geospatial/raster_service.py",
    "backend/app/geospatial/coordinate_utils.py",

    "backend/app/ai/orchestrator.py",
    "backend/app/ai/llm_gateway.py",
    "backend/app/ai/tool_registry.py",
    "backend/app/ai/tools/pfz_tools.py",
    "backend/app/ai/tools/marine_tools.py",
    "backend/app/ai/response_validator.py",

    "backend/app/infrastructure/database/connection.py",
    "backend/app/infrastructure/database/base.py",

    "backend/app/middleware/request_logging.py",
    "backend/app/utils/helpers.py",
    "backend/app/exceptions/handlers.py",

    "backend/requirements.txt",
    "backend/alembic.ini",

    "docs/README.md",
]

# Python package initialization files
PACKAGE_DIRS = [
    "backend/app",
    "backend/app/config",
    "backend/app/api",
    "backend/app/api/v1",
    "backend/app/modules",
    "backend/app/modules/pfz",
    "backend/app/modules/marine",
    "backend/app/modules/dashboard",
    "backend/app/modules/chat",
    "backend/app/ingestion",
    "backend/app/ingestion/sources",
    "backend/app/geospatial",
    "backend/app/ai",
    "backend/app/ai/tools",
    "backend/app/infrastructure",
    "backend/app/infrastructure/database",
    "backend/app/infrastructure/cache",
    "backend/app/infrastructure/logging",
    "backend/app/middleware",
    "backend/app/utils",
    "backend/app/exceptions",
    "backend/workers",
]

created = []
skipped = []

# Create directories
for directory in DIRECTORIES:
    path = ROOT / directory
    path.mkdir(parents=True, exist_ok=True)

# Create Python package files
for directory in PACKAGE_DIRS:
    init_file = ROOT / directory / "__init__.py"

    if init_file.exists():
        skipped.append(str(init_file.relative_to(ROOT)))
    else:
        init_file.touch()
        created.append(str(init_file.relative_to(ROOT)))

# Create placeholder files without overwriting existing files
for file in FILES:
    path = ROOT / file
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        skipped.append(file)
    else:
        path.touch()
        created.append(file)

print("\nORCA initialization completed.")
print(f"\nCreated: {len(created)}")
for item in created:
    print(f"  + {item}")

print(f"\nSkipped existing: {len(skipped)}")
for item in skipped:
    print(f"  - {item}")

print("\nNo existing files were overwritten.")
