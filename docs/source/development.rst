.. _development:

Development Guide
=================

This guide covers building with tests, the code layout, and how to extend and contribute to
Nopayloadclient.

Prerequisites
-------------

- Everything needed for a normal build, see :ref:`install`
- A Nopayloaddb instance at ``localhost:8000`` for running the tests, see the
  `Nopayloaddb Docker quick start <https://bnlnpps.github.io/nopayloaddb/installation.html#docker-quickstart>`_
- Network access at configure time (Catch2 is downloaded when tests are enabled)

Building and Testing
--------------------

**1. Build with tests enabled**

.. code-block:: bash

   cmake -DBUILD_TESTING=ON -S . -B build
   cmake --build build/

**2. Prepare the test environment**

.. code-block:: bash

   mkdir -p /tmp/remote_pl_store

**3. Run the tests**

.. code-block:: bash

   ctest --test-dir build --verbose

   # a single test
   ctest --test-dir build -R test_nopayloadclient --verbose

.. list-table::
   :widths: 30 70
   :header-rows: 1

   * - Test
     - Content
   * - ``test_nopayloadclient``
     - End-to-end test of the C++ API: insert, lookup, clone, override, lock, delete
   * - ``test_cli``
     - End-to-end test of ``cli_npc`` (``tests/test_cli.sh``)

.. note::
   Both tests talk to a real database and use ``config/default.json``. Run them in the order
   above, ``test_cli`` uses a file created by ``test_nopayloadclient``. Without a reachable
   database they only fail after all retries, which takes minutes.

Code Structure
--------------

.. code-block:: text

   nopayloadclient/
   ├── include/nopayloadclient/   # Public headers
   ├── src/                       # Library sources and cli.cpp
   ├── config/                    # Example configuration files
   ├── examples/                  # Example programs
   ├── tests/                     # End-to-end tests
   ├── contrib/                   # Shipped nlohmann/json header
   ├── scripts/                   # Helper scripts (CI setup, DB filling)
   └── docs/                      # This documentation

**Main Components**

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Class
     - Role
   * - ``NoPayloadClient``
     - Public API. Combines the two handlers below and converts errors into response codes.
   * - ``RESTHandler``
     - Translates operations into REST requests and owns the cache
   * - ``RealWrapper``
     - Sends requests with libcurl, including retries
   * - ``FakeWrapper``
     - Built-in example database used with ``use_fake_backend``
   * - ``PLHandler``
     - Copies payload files to ``write_dir`` and resolves paths from ``read_dir_list``
   * - ``CLI``
     - Maps ``cli_npc`` commands to ``NoPayloadClient`` methods

Common Tasks
------------

**Adding a CLI Command**

1. Add a method to the ``CLI`` class (``include/nopayloadclient/cli.hpp``, ``src/cli.cpp``)
2. Register it in the ``CLI`` constructor with ``insertCommand("<name>", &CLI::<method>)``
3. Document it in ``docs/source/cli.rst``

**Adding a Configuration Parameter**

1. Add the key to ``_checkKeys`` in ``src/config.cpp``
2. Add it to every file in ``config/``
3. Document it in ``docs/source/configuration.rst``

**Changing REST Endpoints**

The endpoint names in ``src/resthandler.cpp`` must match the deployed Nopayloaddb version.
Apply the same change to ``src/fakewrapper.cpp``.

Experiment-Specific Clients
---------------------------

``NoPayloadClient`` and ``CLI`` have virtual methods, so that experiments can derive their
own client with additional conventions (naming, IOV mapping, extra commands):

.. code-block:: cpp

   #include <nopayloadclient/nopayloadclient.hpp>

   class MyExperimentClient : public nopayloadclient::NoPayloadClient {
   public:
       using NoPayloadClient::NoPayloadClient;

       // look up by run number only
       nlohmann::json getUrlDictForRun(long long run) {
           return getUrlDict(run, 0);
       }
   };

.. warning::
   Existing derived libraries are built and tested against every change of this repository.
   Changing public method signatures or the response format breaks them.

Building the Documentation
--------------------------

.. code-block:: bash

   cd docs
   pip install -r requirements.txt
   make html

The pages are written to ``docs/build/html/``. On every push to ``main``, they are built and
published by the ``Documentation`` GitHub workflow.

Contributing
------------

1. Fork the repository and create a feature branch
2. Make your changes, add or adapt tests
3. Run the tests against a local Nopayloaddb
4. Update the documentation
5. Open a pull request against ``main``

Report bugs and request features on
`GitHub Issues <https://github.com/BNLNPPS/nopayloadclient/issues>`_.
