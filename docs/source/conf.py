# -*- coding: utf-8 -*-
#
# Configuration file for the Sphinx documentation builder.
#
# This file contains configuration options for building the Nopayloadclient documentation.
# For a full list of options, see the documentation:
# http://www.sphinx-doc.org/en/master/config

# -- Project information -----------------------------------------------------

project = u'Nopayloadclient'
copyright = u'2026, The HEP Software Foundation'
author = u'HEP Software Foundation'

# The short X.Y version
version = u'0.0.3'  # TODO: Implement automatic versioning (latest git tag)
# The full version, including alpha/beta/rc tags
release = u'0.0.3'

# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom ones.
extensions = [
    # Third-party extensions for enhanced documentation
    'sphinx_tabs.tabs',
    'sphinx_copybutton',
    'sphinx_design',
    'sphinxcontrib.mermaid',
]

# Source file suffix
source_suffix = '.rst'

# The master toctree document
master_doc = 'index'

# Language for content autogeneration and localization
language = 'en'

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = [
    '_build',
    'Thumbs.db',
    '.DS_Store',
]

# The name of the Pygments (syntax highlighting) style to use.
pygments_style = 'sphinx'

# -- Options for HTML output ------------------------------------------------

# The theme to use for HTML and HTML Help pages
html_theme = "sphinx_book_theme"

# Theme options are theme-specific and customize the look and feel
html_theme_options = {
    "repository_url": "https://github.com/BNLNPPS/nopayloadclient",
    "use_repository_button": True,
    "use_issues_button": True,
    "use_edit_page_button": True,
    "use_download_button": True,
    "path_to_docs": "docs/source/",
    "repository_branch": "main",
    "logo": {
        "image_light": "_static/HSFLogo.png",
        "image_dark": "_static/HSFLogo.png",
    },
    # Navigation
    "collapse_navigation": False,
    "navigation_depth": 4,
    "show_navbar_depth": 2,

    # Table of contents
    "show_toc_level": 2,
    "toc_title": "Contents",

    # Header/Footer
    "extra_footer": "",

    # Theme styling
    "primary_sidebar_end": ["sidebar-ethical-ads"],
    "secondary_sidebar_items": ["page-toc", "edit-this-page"],
}

# Custom CSS files (relative to _static path)
html_css_files = [
    'custom.css',
]

# Logo
html_logo = "_static/HSFLogo.png"

# Favicon
html_favicon = "_static/HSFLogo.png"

# Title shown in the browser tab and the sidebar
html_title = f"{project} v{version}"

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ['_static']

# Don't show "Built with Sphinx" in footer
html_show_sphinx = False

# Show copyright in footer
html_show_copyright = True

# Show last updated timestamp
html_last_updated_fmt = '%b %d, %Y'

# -- Options for LaTeX output -----------------------------------------------

latex_elements = {
    # The paper size ('letterpaper' or 'a4paper')
    'papersize': 'letterpaper',

    # The font size ('10pt', '11pt' or '12pt')
    'pointsize': '10pt',

    # Additional stuff for the LaTeX preamble
    'preamble': '',

    # Latex figure (float) alignment
    'figure_align': 'htbp',
}

# Grouping the document tree into LaTeX files
latex_documents = [
    (master_doc, 'nopayloadclient.tex', u'Nopayloadclient Documentation',
     u'HEP Software Foundation', 'manual'),
]

# -- Options for manual page output -----------------------------------------

# One entry per manual page. List of tuples
# (source start file, name, description, authors, manual section).
man_pages = [
    (master_doc, 'nopayloadclient', u'Nopayloadclient Documentation',
     [author], 1)
]

# -- Options for Texinfo output ---------------------------------------------

# Grouping the document tree into Texinfo files
texinfo_documents = [
    (master_doc, 'nopayloadclient', u'Nopayloadclient Documentation',
     author, 'nopayloadclient', 'C++ client for the Nopayloaddb conditions database.',
     'Miscellaneous'),
]

# -- Options for Epub output ------------------------------------------------

# Bibliographic Dublin Core info
epub_title = project
epub_author = author
epub_publisher = author
epub_copyright = copyright

# The unique identifier of the text
epub_identifier = 'nopayloadclient'

# A unique identification for the text
epub_uid = 'nopayloadclient'

# A list of files that should not be packed into the epub file
epub_exclude_files = ['search.html']

# -- Options for linkcheck builder ------------------------------------------

# Regular expressions that match URIs that should not be checked
linkcheck_ignore = [
    # Local links that might not be available during CI
    r'http://localhost.*',
    r'http://127\.0\.0\.1.*',
    # Anchors that might not exist yet
    r'.*#.*',
]

# -- Options for sphinx-copybutton ------------------------------------------

# Strip prompts from copied code
copybutton_prompt_text = r">>> |\.\.\. |\$ |In \[\d*\]: | {2,5}\.\.\.: | {5,8}: "
copybutton_prompt_is_regexp = True
copybutton_only_copy_prompt_lines = True

# -- Options for sphinx-tabs --------------------------------------------

# Configure sphinx-tabs behavior
sphinx_tabs_disable_tab_closing = True
sphinx_tabs_valid_builders = ['html', 'linkcheck']

# -- HTML context configuration ---------------------------------------------

html_context = {
    # GitHub integration
    "github_url": "https://github.com/BNLNPPS/nopayloadclient",
    "github_user": "BNLNPPS",
    "github_repo": "nopayloadclient",
    "github_version": "main",
    "doc_path": "docs/source",

    # Version information
    "version": version,
    "release": release,

    # Additional context for templates
    "project_name": "Nopayloadclient",
    "project_description": "C++ client for the Nopayloaddb conditions database",
    "organization": "HEP Software Foundation",
}
