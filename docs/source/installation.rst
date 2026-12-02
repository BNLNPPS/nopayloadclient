.. _install:

Installation
============

Nopayloadclient is built from source with CMake. The build produces the shared library
``libnopayloadclient`` and the command line tool ``cli_npc``.

.. note::
   The client needs a Nopayloaddb service to talk to. To start one locally, follow the
   `Nopayloaddb Docker quick start <https://bnlnpps.github.io/nopayloaddb/installation.html#docker-quickstart>`_.

.. _prerequisites:

Prerequisites
-------------

- **C++17 compiler** (e.g. GCC 9 or newer, or a recent Clang)
- **CMake 3.20+**
- **libcurl** with development headers
- **Git** (for cloning the repository)

The `nlohmann/json <https://github.com/nlohmann/json>`_ header is shipped with the
repository under ``contrib/``, there is nothing to install for it.

.. tabs::

   .. tab:: Ubuntu/Debian

      .. code-block:: bash

         sudo apt-get update
         sudo apt-get install -y g++ cmake git libcurl4-openssl-dev

   .. tab:: RHEL/AlmaLinux/Fedora

      .. code-block:: bash

         sudo dnf install -y gcc-c++ cmake git libcurl-devel

   .. tab:: macOS

      .. code-block:: bash

         # Compiler and libcurl come with the Xcode Command Line Tools
         xcode-select --install

         # Using Homebrew
         brew install cmake

Build and Install
-----------------

1. **Clone the Repository**

   .. code-block:: bash

      git clone https://github.com/BNLNPPS/nopayloadclient.git
      cd nopayloadclient

2. **Configure, Build and Install**

   .. code-block:: bash

      cmake -S . -B build -DCMAKE_INSTALL_PREFIX=<install_prefix>
      cmake --build build/
      cmake --install build/

   Without ``-DCMAKE_INSTALL_PREFIX`` the files go to the system default (e.g. ``/usr/local``),
   which usually requires ``sudo`` for the last command.

3. **Set Up the Environment**

   Only needed for a custom install prefix:

   .. code-block:: bash

      export PATH=<install_prefix>/bin:$PATH
      export LD_LIBRARY_PATH=<install_prefix>/lib:$LD_LIBRARY_PATH

   On macOS use ``DYLD_LIBRARY_PATH`` instead of ``LD_LIBRARY_PATH``.

4. **Select a Configuration File**

   .. code-block:: bash

      export NOPAYLOADCLIENT_CONF=/path/to/config.json

   See :doc:`configuration` for the content of this file.

   .. warning::
      If ``NOPAYLOADCLIENT_CONF`` is not set, the client reads ``config/default.json`` from
      the **source directory it was built from**. That path is fixed at build time, so always
      set the variable when the source tree is moved, deleted, or not available on the machine.

5. **Verify the Installation**

   .. code-block:: bash

      cli_npc checkConnection

   .. code-block:: json

      {
          "code": 0,
          "msg": "connection is good"
      }

Installed Files
---------------

.. list-table::
   :widths: 40 60
   :header-rows: 1

   * - Path
     - Content
   * - ``<install_prefix>/bin/cli_npc``
     - Command line tool, see :doc:`cli`
   * - ``<install_prefix>/lib/libnopayloadclient.so``
     - Shared library (``.dylib`` on macOS)
   * - ``<install_prefix>/include/nopayloadclient/``
     - Public headers, see :doc:`cpp_api`

Build Options
-------------

Pass these with ``-D<option>=<value>`` to the first ``cmake`` command:

.. list-table::
   :widths: 35 45 20
   :header-rows: 1

   * - Option
     - Description
     - Default
   * - ``CMAKE_INSTALL_PREFIX``
     - Where to install the library, headers and ``cli_npc``
     - system default
   * - ``INCLUDE_DIR_NLOHMANN_JSON``
     - Directory containing ``nlohmann/json.hpp``, to use your own copy instead of the shipped one
     - ``contrib/``
   * - ``BUILD_SHARED_LIBS``
     - Build a shared (``ON``) or static (``OFF``) library
     - ``ON``
   * - ``BUILD_TESTING``
     - Build the tests, see :doc:`development`
     - ``OFF``
   * - ``CMAKE_CXX_STANDARD``
     - C++ standard, 17 or newer
     - ``17``

.. _link-your-code:

Using the Library in Your Project
---------------------------------

Include the two headers and link against ``nopayloadclient`` and ``curl``:

.. code-block:: cpp

   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

.. code-block:: bash

   g++ -std=c++17 my_program.cpp -o my_program \
       -I<install_prefix>/include \
       -I<nlohmann_include_dir> \
       -L<install_prefix>/lib -lnopayloadclient -lcurl

.. note::
   The ``nlohmann/json.hpp`` header is **not** copied to the install prefix.
   ``<nlohmann_include_dir>`` is either the ``contrib/`` directory of the nopayloadclient
   source tree or the include directory of your own nlohmann/json installation.

Troubleshooting
---------------

**CMake Cannot Find CURL**

.. code-block:: text

   Could NOT find CURL (missing: CURL_LIBRARY CURL_INCLUDE_DIR)

**Solution:** Install the libcurl development package (see :ref:`prerequisites`).

**Library Not Found at Runtime**

.. code-block:: text

   cli_npc: error while loading shared libraries: libnopayloadclient.so: cannot open shared object file

**Solution:** Add ``<install_prefix>/lib`` to ``LD_LIBRARY_PATH`` (``DYLD_LIBRARY_PATH`` on macOS).

**Configuration File Not Found**

.. code-block:: text

   config file does not exist: /path/to/config.json

**Solution:** Check the value of ``NOPAYLOADCLIENT_CONF``. If it is unset, the default file in
the original source directory must still exist.

More problems and solutions are listed in :doc:`troubleshooting`.

Next Steps
----------

1. **First Steps**: Follow the :doc:`quickstart`
2. **Configuration**: Adapt the client to your site in :doc:`configuration`
3. **Workflows**: See :doc:`usage` for common operations
