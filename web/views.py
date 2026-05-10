import requests
from django.shortcuts import render, redirect
from django.contrib import messages


BASE_URL = 'http://127.0.0.1:8000/api'


def get_auth_headers(request):
    token = request.session.get('access_token')
    if token:
        return {'Authorization': f'Bearer {token}'}
    return {}


def login_required_session(request):
    """Vérifie si l'utilisateur est connecté"""
    if not request.session.get('user_id'):
        messages.warning(
            request,
            'Vous devez vous connecter pour accéder à cette page.'
        )
        return False
    return True


# ─── AUTH VIEWS ─────────────────────────────────────────────

def login_view(request):
    if request.session.get('user_id'):
        return redirect('books_list')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            response = requests.post(f'{BASE_URL}/auth/login/', json={
                'email': email,
                'password': password
            })

            if response.status_code == 200:
                data = response.json()
                request.session['access_token'] = data['access']
                request.session['refresh_token'] = data['refresh']

                profile_response = requests.get(
                    f'{BASE_URL}/auth/profile/',
                    headers={'Authorization': f'Bearer {data["access"]}'}
                )
                if profile_response.status_code == 200:
                    profile = profile_response.json()
                    request.session['user_id'] = profile['id']
                    request.session['username'] = profile['username']
                    request.session['email'] = profile['email']
                    request.session['role'] = profile['role']

                messages.success(
                    request,
                    f'Bienvenue {request.session["username"]} !'
                )
                return redirect('books_list')
            else:
                messages.error(
                    request,
                    'Email ou mot de passe incorrect.'
                )
        except Exception:
            messages.error(request, 'Erreur de connexion au serveur.')

    return render(request, 'auth/login.html')


def register_view(request):
    if request.session.get('user_id'):
        return redirect('books_list')

    if request.method == 'POST':
        data = {
            'username': request.POST.get('username'),
            'email': request.POST.get('email'),
            'full_name': request.POST.get('full_name'),
            'phone': request.POST.get('phone'),
            'address': request.POST.get('address'),
            'password': request.POST.get('password'),
            'password2': request.POST.get('password2'),
        }

        try:
            response = requests.post(
                f'{BASE_URL}/auth/register/', json=data
            )

            if response.status_code == 201:
                messages.success(
                    request,
                    'Compte créé avec succès ! Connectez-vous.'
                )
                return redirect('login_view')
            else:
                errors = response.json()
                for field, error in errors.items():
                    if isinstance(error, list):
                        messages.error(request, f'{field}: {error[0]}')
                    else:
                        messages.error(request, str(error))
        except Exception:
            messages.error(request, 'Erreur de connexion au serveur.')

    return render(request, 'auth/register.html')


def logout_view(request):
    try:
        refresh_token = request.session.get('refresh_token')
        if refresh_token:
            requests.post(
                f'{BASE_URL}/auth/logout/',
                json={'refresh': refresh_token},
                headers=get_auth_headers(request)
            )
    except Exception:
        pass
    request.session.flush()
    messages.success(request, 'Déconnexion réussie !')
    return redirect('login_view')


# ─── LIBRARY VIEWS (Connexion obligatoire) ──────────────────

def books_list(request):
    if not login_required_session(request):
        return redirect('login_view')

    query = request.GET.get('q', '')
    categorie = request.GET.get('categorie', '')

    try:
        if query or categorie:
            params = {}
            if query:
                params['q'] = query
            if categorie:
                params['categorie'] = categorie
            response = requests.get(
                f'{BASE_URL}/library/books/search/',
                params=params
            )
        else:
            response = requests.get(f'{BASE_URL}/library/books/')

        books = response.json().get('books', [])
        count = response.json().get('count', 0)
    except Exception:
        books = []
        count = 0
        messages.error(request, 'Erreur lors du chargement des livres.')

    categories = [
        ('roman', 'Roman'),
        ('science', 'Science'),
        ('histoire', 'Histoire'),
        ('informatique', 'Informatique'),
        ('philosophie', 'Philosophie'),
        ('art', 'Art'),
        ('religion', 'Religion'),
        ('autre', 'Autre'),
    ]

    return render(request, 'library/books.html', {
        'books': books,
        'count': count,
        'query': query,
        'categorie': categorie,
        'categories': categories,
    })


def book_detail(request, pk):
    if not login_required_session(request):
        return redirect('login_view')

    try:
        response = requests.get(f'{BASE_URL}/library/books/{pk}/')
        if response.status_code == 200:
            book = response.json()
        else:
            messages.error(request, 'Livre non trouvé.')
            return redirect('books_list')
    except Exception:
        messages.error(request, 'Erreur lors du chargement du livre.')
        return redirect('books_list')

    return render(request, 'library/book_detail.html', {'book': book})


# ─── CHATBOT VIEW (Connexion obligatoire) ───────────────────

def chat_view(request):
    if not login_required_session(request):
        return redirect('login_view')

    return render(request, 'chatbot/chat.html')


# ─── DASHBOARD VIEWS (Admin only) ───────────────────────────

def dashboard_books(request):
    if not login_required_session(request):
        return redirect('login_view')

    if request.session.get('role') != 'admin':
        messages.error(request, 'Accès refusé. Admins seulement.')
        return redirect('books_list')

    try:
        response = requests.get(
            f'{BASE_URL}/library/books/',
            headers=get_auth_headers(request)
        )
        books = response.json().get('books', [])
        total = response.json().get('count', 0)
        available = sum(1 for b in books if b['statut'] == 'disponible')
        borrowed = sum(1 for b in books if b['statut'] == 'emprunté')
    except Exception:
        books = []
        total = available = borrowed = 0

    return render(request, 'dashboard/books.html', {
        'books': books,
        'total': total,
        'available': available,
        'borrowed': borrowed,
    })


def dashboard_users(request):
    if not login_required_session(request):
        return redirect('login_view')

    if request.session.get('role') != 'admin':
        messages.error(request, 'Accès refusé. Admins seulement.')
        return redirect('books_list')

    try:
        response = requests.get(
            f'{BASE_URL}/auth/users/',
            headers=get_auth_headers(request)
        )
        data = response.json()
        users = data.get('users', [])
        total = data.get('count', 0)
        admins = sum(1 for u in users if u['role'] == 'admin')
    except Exception:
        users = []
        total = admins = 0

    return render(request, 'dashboard/users.html', {
        'users': users,
        'total': total,
        'admins': admins,
    })