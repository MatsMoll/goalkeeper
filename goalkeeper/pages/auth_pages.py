"""Authentication page templates for login and signup."""

from htmlkit import Node, div, h1, h2, form, label, input, button, p, a

from goalkeeper.pages.layout import base_layout


def login_page() -> Node:
    """Generate login page with email/password form.

    Returns:
        Node: Complete HTML page with login form
    """
    return base_layout(
        "Login - Goalkeeper",
        # Centered card container
        div(
            div(
                # Card
                div(
                    # Header
                    div(
                        h1("Welcome Back", class_="text-3xl font-bold text-gray-900 mb-2"),
                        p("Sign in to track your goals", class_="text-gray-600"),
                        class_="text-center mb-8"
                    ),

                    # Login form
                    form(
                        # Email field
                        div(
                            label(
                                "Email",
                                for_="email",
                                class_="block text-sm font-medium text-gray-700 mb-2"
                            ),
                            input(
                                type="email",
                                id="email",
                                name="email",
                                required=True,
                                placeholder="you@example.com",
                                class_="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                            ),
                            class_="mb-6"
                        ),

                        # Password field
                        div(
                            label(
                                "Password",
                                for_="password",
                                class_="block text-sm font-medium text-gray-700 mb-2"
                            ),
                            input(
                                type="password",
                                id="password",
                                name="password",
                                required=True,
                                placeholder="Enter your password",
                                class_="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                            ),
                            class_="mb-6"
                        ),

                        # Submit button
                        button(
                            "Sign In",
                            type="submit",
                            class_="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold py-3 px-4 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg"
                        ),

                        action="/auth/login",
                        method="post",
                        class_="space-y-6"
                    ),

                    # Signup link
                    div(
                        p(
                            "Don't have an account? ",
                            a(
                                "Sign up",
                                href="/auth/signup",
                                class_="text-blue-600 hover:text-blue-700 font-medium"
                            ),
                            class_="text-center text-gray-600"
                        ),
                        class_="mt-6"
                    ),

                    class_="bg-white rounded-xl shadow-xl p-8 max-w-md w-full"
                ),
                class_="flex items-center justify-center min-h-[calc(100vh-200px)]"
            ),
            class_="max-w-7xl mx-auto"
        ),
        user=None
    )


def signup_page() -> Node:
    """Generate signup page with username/email/password form.

    Returns:
        Node: Complete HTML page with signup form
    """
    return base_layout(
        "Sign Up - Goalkeeper",
        # Centered card container
        div(
            div(
                # Card
                div(
                    # Header
                    div(
                        h1("Create Account", class_="text-3xl font-bold text-gray-900 mb-2"),
                        p("Start tracking your goals today", class_="text-gray-600"),
                        class_="text-center mb-8"
                    ),

                    # Signup form
                    form(
                        # Username field
                        div(
                            label(
                                "Username",
                                for_="username",
                                class_="block text-sm font-medium text-gray-700 mb-2"
                            ),
                            input(
                                type="text",
                                id="username",
                                name="username",
                                required=True,
                                placeholder="Choose a username",
                                class_="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                            ),
                            class_="mb-6"
                        ),

                        # Email field
                        div(
                            label(
                                "Email",
                                for_="email",
                                class_="block text-sm font-medium text-gray-700 mb-2"
                            ),
                            input(
                                type="email",
                                id="email",
                                name="email",
                                required=True,
                                placeholder="you@example.com",
                                class_="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                            ),
                            class_="mb-6"
                        ),

                        # Password field
                        div(
                            label(
                                "Password",
                                for_="password",
                                class_="block text-sm font-medium text-gray-700 mb-2"
                            ),
                            input(
                                type="password",
                                id="password",
                                name="password",
                                required=True,
                                placeholder="Create a strong password",
                                class_="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                            ),
                            class_="mb-6"
                        ),

                        # Submit button
                        button(
                            "Create Account",
                            type="submit",
                            class_="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold py-3 px-4 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg"
                        ),

                        action="/auth/signup",
                        method="post",
                        class_="space-y-6"
                    ),

                    # Login link
                    div(
                        p(
                            "Already have an account? ",
                            a(
                                "Sign in",
                                href="/auth/login",
                                class_="text-blue-600 hover:text-blue-700 font-medium"
                            ),
                            class_="text-center text-gray-600"
                        ),
                        class_="mt-6"
                    ),

                    class_="bg-white rounded-xl shadow-xl p-8 max-w-md w-full"
                ),
                class_="flex items-center justify-center min-h-[calc(100vh-200px)]"
            ),
            class_="max-w-7xl mx-auto"
        ),
        user=None
    )
