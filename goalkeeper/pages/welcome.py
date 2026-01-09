"""Welcome page component for Goalkeeper goal tracking application."""

from htmlkit import Node, html, head, body, title, meta, script, div, h1, h2, h3, p, button, a, span


def welcome_page() -> Node:
    """Generate the welcome/landing page for Goalkeeper.

    A modern, animated landing page that explains the purpose of the application
    and showcases example use cases for goal tracking.

    Returns:
        Node: The complete HTML page with Tailwind CSS styling
    """
    return html(
        head(
            meta(charset="UTF-8"),
            meta(
                name="viewport",
                content="width=device-width, initial-scale=1.0"
            ),
            title("Goalkeeper - Track Your Goals Over Time"),
            script(src="https://cdn.tailwindcss.com"),
            # Custom animation styles
            script("""
                tailwind.config = {
                    theme: {
                        extend: {
                            animation: {
                                'fade-in': 'fadeIn 0.8s ease-in',
                                'fade-in-up': 'fadeInUp 1s ease-out',
                                'fade-in-delay': 'fadeIn 1s ease-in 0.3s both',
                            },
                            keyframes: {
                                fadeIn: {
                                    '0%': { opacity: '0' },
                                    '100%': { opacity: '1' }
                                },
                                fadeInUp: {
                                    '0%': { opacity: '0', transform: 'translateY(20px)' },
                                    '100%': { opacity: '1', transform: 'translateY(0)' }
                                }
                            }
                        }
                    }
                }
            """),
        ),
        body(
            # Main container with gradient background
            div(
                # Hero section
                div(
                    # Top navigation
                    div(
                        div(
                            span("🥅 Goalkeeper", class_="text-white text-2xl font-bold"),
                            div(
                                a(
                                    "Login",
                                    href="/auth/login",
                                    class_="text-white hover:text-blue-100 px-4 py-2 rounded transition-colors"
                                ),
                                a(
                                    "Sign Up",
                                    href="/auth/signup",
                                    class_="bg-white text-blue-600 hover:bg-blue-50 px-6 py-2 rounded-lg font-semibold transition-colors"
                                ),
                                class_="flex gap-4 items-center"
                            ),
                            class_="flex justify-between items-center"
                        ),
                        class_="container mx-auto px-4 py-6"
                    ),

                    div(
                        # Logo/Icon area
                        div(
                            span("🥅", class_="text-6xl mb-4 block animate-fade-in"),
                            class_="text-center"
                        ),

                        # Main heading
                        h1(
                            "Goalkeeper",
                            class_="text-5xl md:text-6xl font-bold text-white mb-6 text-center animate-fade-in-up"
                        ),

                        # Subtitle
                        p(
                            "Track your goals over time and celebrate every milestone",
                            class_="text-xl md:text-2xl text-blue-100 text-center max-w-2xl mx-auto mb-12 animate-fade-in-delay"
                        ),

                        # CTA Buttons
                        div(
                            a(
                                "Get Started",
                                href="/auth/signup",
                                class_="bg-white text-blue-600 font-bold py-4 px-8 rounded-lg text-lg hover:bg-blue-50 hover:scale-105 transform transition-all duration-200 shadow-lg hover:shadow-xl animate-fade-in-delay inline-block"
                            ),
                            a(
                                "Sign In",
                                href="/auth/login",
                                class_="bg-transparent border-2 border-white text-white font-bold py-4 px-8 rounded-lg text-lg hover:bg-white hover:text-blue-600 hover:scale-105 transform transition-all duration-200 shadow-lg hover:shadow-xl animate-fade-in-delay inline-block ml-4"
                            ),
                            class_="text-center mb-16"
                        ),

                        class_="container mx-auto px-4 pt-12 pb-16"
                    ),
                    class_="bg-gradient-to-br from-blue-600 via-blue-700 to-purple-700 min-h-screen pb-20"
                ),

                # Features/Examples section
                div(
                    div(
                        # Section heading
                        h2(
                            "What can you track?",
                            class_="text-4xl font-bold text-gray-800 text-center mb-4"
                        ),
                        p(
                            "Set meaningful goals and watch your progress unfold",
                            class_="text-xl text-gray-600 text-center mb-16"
                        ),

                        # Example cards grid
                        div(
                            # Card 1: Exercise
                            _goal_card(
                                icon="💪",
                                title="Exercise 100 times",
                                description="Build a consistent fitness habit by tracking your workouts throughout the year",
                                timeframe="By end of year",
                                color="blue"
                            ),

                            # Card 2: Dinner parties
                            _goal_card(
                                icon="🍽️",
                                title="Host dinner parties",
                                description="Strengthen friendships by hosting monthly gatherings and creating memories",
                                timeframe="Once a month",
                                color="purple"
                            ),

                            # Card 3: Reading
                            _goal_card(
                                icon="📚",
                                title="Read 10 books",
                                description="Expand your knowledge and imagination with a reading challenge this year",
                                timeframe="This year",
                                color="green"
                            ),

                            # Card 4: Marathon
                            _goal_card(
                                icon="🏃",
                                title="Complete a marathon",
                                description="Train consistently and achieve your personal fitness milestone",
                                timeframe="6 months",
                                color="orange"
                            ),

                            class_="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8"
                        ),

                        class_="container mx-auto px-4 py-20"
                    ),
                    class_="bg-gray-50 -mt-10"
                ),

                # How it works section
                div(
                    div(
                        h2(
                            "How it works",
                            class_="text-4xl font-bold text-gray-800 text-center mb-16"
                        ),

                        div(
                            # Step 1
                            _step_card(
                                number="1",
                                title="Set your goal",
                                description="Define what you want to achieve and set a target date"
                            ),

                            # Step 2
                            _step_card(
                                number="2",
                                title="Track progress",
                                description="Log your achievements as you work toward your goal"
                            ),

                            # Step 3
                            _step_card(
                                number="3",
                                title="Celebrate success",
                                description="Watch your progress grow and celebrate when you reach your target"
                            ),

                            class_="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto"
                        ),

                        # Final CTA
                        div(
                            h2(
                                "Ready to achieve your goals?",
                                class_="text-3xl font-bold text-gray-800 text-center mb-6"
                            ),
                            div(
                                a(
                                    "Start Tracking Now",
                                    href="/auth/signup",
                                    class_="bg-gradient-to-r from-blue-600 to-purple-600 text-white font-bold py-4 px-10 rounded-lg text-lg hover:from-blue-700 hover:to-purple-700 hover:scale-105 transform transition-all duration-200 shadow-lg hover:shadow-xl inline-block"
                                ),
                                class_="text-center"
                            ),
                            class_="mt-20"
                        ),

                        class_="container mx-auto px-4 py-20"
                    ),
                    class_="bg-white"
                ),

                # Footer
                div(
                    div(
                        p(
                            "Goalkeeper - Track your goals, achieve your dreams",
                            class_="text-gray-400 text-center"
                        ),
                        class_="container mx-auto px-4 py-8"
                    ),
                    class_="bg-gray-800"
                ),

                class_="min-h-screen"
            )
        )
    )


def _goal_card(
    icon: str,
    title: str,
    description: str,
    timeframe: str,
    color: str = "blue"
) -> Node:
    """Create a goal example card.

    Args:
        icon: Emoji icon for the goal
        title: Goal title
        description: Goal description
        timeframe: Time period for the goal
        color: Color theme (blue, purple, green, orange)

    Returns:
        Node: A styled card component
    """
    color_classes = {
        "blue": "from-blue-500 to-blue-600",
        "purple": "from-purple-500 to-purple-600",
        "green": "from-green-500 to-green-600",
        "orange": "from-orange-500 to-orange-600",
    }

    gradient = color_classes.get(color, color_classes["blue"])

    return div(
        # Icon header with gradient
        div(
            span(icon, class_="text-4xl"),
            class_=f"bg-gradient-to-br {gradient} text-white p-6 rounded-t-lg text-center h-24 flex items-center justify-center"
        ),

        # Card content
        div(
            h3(title, class_="text-xl font-bold text-gray-800 mb-3"),
            p(description, class_="text-gray-600 mb-4 text-sm leading-relaxed"),
            div(
                span("⏱️", class_="mr-2"),
                span(timeframe, class_="text-gray-500 text-sm font-medium"),
                class_="flex items-center"
            ),
            class_="p-6"
        ),

        class_="bg-white rounded-lg shadow-lg hover:shadow-xl transition-shadow duration-300 overflow-hidden transform hover:-translate-y-1 transition-transform"
    )


def _step_card(number: str, title: str, description: str) -> Node:
    """Create a 'how it works' step card.

    Args:
        number: Step number
        title: Step title
        description: Step description

    Returns:
        Node: A styled step card component
    """
    return div(
        # Step number badge
        div(
            span(
                number,
                class_="text-3xl font-bold text-white"
            ),
            class_="w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-6 shadow-lg"
        ),

        # Step content
        div(
            h3(title, class_="text-2xl font-bold text-gray-800 mb-3 text-center"),
            p(description, class_="text-gray-600 text-center leading-relaxed"),
            class_=""
        ),

        class_="text-center"
    )
