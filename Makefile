preview :  
	uv run python manage.py runserver

mm :
	uv run python manage.py makemigrations

migrate : 
	uv run python manage.py migrate

tailwind-build :
	uv run python manage.py tailwind build

tailwind-start :
	uv run python manage.py tailwind start
