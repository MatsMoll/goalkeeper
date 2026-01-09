"""Base layout template for Goalkeeper application."""

from htmlkit import (
    Node,
    form,
    html,
    head,
    body,
    title,
    meta,
    script,
    div,
    nav,
    a,
    span,
    button
)
from htmlkit.tags import unwrap

from goalkeeper.db.models import User


def base_layout(page_title: str, *content: Node, user: User | None = None) -> Node:
    """Generate base layout with navigation and content area.

    Args:
        page_title: Page title for the <title> tag
        *content: Variable number of content nodes to render in main area
        user: Optional authenticated user for conditional nav links

    Returns:
        Node: Complete HTML page with navigation and content
    """
    return html(
        head(
            meta(charset="UTF-8"),
            meta(
                name="viewport",
                content="width=device-width, initial-scale=1.0"
            ),
            title(page_title),
            script(src="https://cdn.tailwindcss.com"),
        ),
        body(
            # Navigation bar
            nav(
                div(
                    div(
                        # Logo/Brand
                        a(
                            span("🥅", class_="text-2xl mr-2"),
                            span("Goalkeeper", class_="text-xl font-bold text-white"),
                            href="/",
                            class_="flex items-center hover:opacity-80 transition-opacity"
                        ),

                        # Navigation links
                        div(
                            # Conditional navigation based on authentication
                            unwrap(
                                user,
                                lambda user: div(
                                    a(
                                        "My Goals",
                                        href="/goals",
                                        class_="text-blue-100 hover:text-white px-3 py-2 rounded-md text-sm font-medium transition-colors"
                                    ),
                                    form(
                                        button(
                                            "Logout",
                                            type_="submit",
                                            class_="bg-blue-700 hover:bg-blue-800 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                                        ),
                                        method="POST",
                                        action="/auth/logout",
                                        class_="my-0"

                                    ),
                                    class_="flex items-center gap-4"
                                ) 
                            ).else_if(
                                True, 
                                lambda: div(
                                    a(
                                        "Login",
                                        href="/auth/login",
                                        class_="text-blue-100 hover:text-white px-3 py-2 rounded-md text-sm font-medium transition-colors"
                                    ),
                                    a(
                                        "Sign Up",
                                        href="/auth/signup",
                                        class_="bg-white text-blue-600 hover:bg-blue-50 px-4 py-2 rounded-md text-sm font-medium transition-colors"
                                    ),
                                    class_="flex items-center gap-4"
                                )
                            ),
                            class_="flex items-center"
                        ),

                        class_="flex justify-between items-center"
                    ),
                    class_="container mx-auto px-4 sm:px-6 lg:px-8"
                ),
                class_="bg-gradient-to-r from-blue-600 to-indigo-700 shadow-lg"
            ),

            # Main content area with gray background
            div(
                div(
                    *content,
                    class_="container mx-auto px-4 sm:px-6 lg:px-8 py-8"
                ),
                class_="min-h-screen bg-gray-100"
            ),

            class_="min-h-screen"
        )
    )
