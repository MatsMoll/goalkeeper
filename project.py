from nobs import Project, FastAPIApp

from goalkeeper import app
from goalkeeper.settings import AppSettings


project = Project(
    name="goalkeeper",
    shared_secrets=[AppSettings],

    app=FastAPIApp(
        app,
        secrets=[AppSettings]
    ),


)
