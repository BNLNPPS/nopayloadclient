.. _quickstart:

Quick Start
===========

This page goes from a fresh installation to a first payload lookup, first on the command
line and then in C++.

The quick start assumes default values for the configuration file, which is shipped with the source code as
``config/default.json``. See :doc:`configuration` for details on how to write your own.

**Prerequisites:**

- Nopayloadclient is installed, see :ref:`install`
- A Nopayloaddb instance is reachable at ``localhost:8000``, see the
  `Nopayloaddb Docker quick start <https://bnlnpps.github.io/nopayloaddb/installation.html#docker-quickstart>`_

Prepare the Environment
-----------------------

1. **Create the Payload Directory**

   The default configuration stores payload files in ``/tmp/remote_pl_store/``. The
   directory must exist:

   .. code-block:: bash

      mkdir -p /tmp/remote_pl_store

2. **Select the Default Configuration**

   From the ``nopayloadclient`` source directory:

   .. code-block:: bash

      export NOPAYLOADCLIENT_CONF=$PWD/config/default.json

3. **Check the Connection**

   .. code-block:: bash

      cli_npc checkConnection

   .. code-block:: json

      {
          "code": 0,
          "msg": "connection is good"
      }

   Every command answers in this format: ``code`` is ``0`` on success, ``msg`` holds the
   result or the error text.

First Payload with the Command Line
-----------------------------------

1. **Create a Global Tag and a Payload Type**

   .. code-block:: bash

      cli_npc createGlobalTag example_gt
      cli_npc createPayloadType example_pt

2. **Insert a Payload**

   Create a file and declare it valid from major IOV ``7``, minor IOV ``0`` onwards:

   .. code-block:: bash

      echo "calibration constants v1" > /tmp/calib_v1.dat
      cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0

   .. code-block:: json

      {
          "code": 0,
          "msg": "successfully inserted payload"
      }

3. **Look It Up**

   Ask which payloads are valid at major IOV ``11``, minor IOV ``0``:

   .. code-block:: bash

      cli_npc getUrlDict example_gt 11 0

   .. code-block:: json

      {
          "code": 0,
          "msg": {
              "example_pt": "/tmp/remote_pl_store/example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat"
          }
      }

   The result maps every payload type of the global tag to the full path of the valid file.

The Same in C++
---------------

.. code-block:: cpp

   #include <iostream>
   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

   int main() {
       // all operations of this client refer to the global tag "example_gt"
       nopayloadclient::NoPayloadClient client("example_gt");

       // insert: valid from (major, minor) = (20, 0) onwards
       nlohmann::json resp = client.insertPayload("example_pt", "/tmp/calib_v1.dat", 20, 0);
       if (resp["code"] != 0) {
           std::cerr << "insert failed: " << resp["msg"] << std::endl;
           return 1;
       }

       // lookup: which files are valid at (major, minor) = (25, 0)?
       resp = client.getUrlDict(25, 0);
       if (resp["code"] != 0) {
           std::cerr << "lookup failed: " << resp["msg"] << std::endl;
           return 1;
       }
       for (auto& [pl_type, url] : resp["msg"].items()) {
           std::cout << pl_type << " -> " << url.get<std::string>() << std::endl;
       }
       return 0;
   }

Compile and run it (see :ref:`link-your-code` for the placeholders):

.. code-block:: bash

   g++ -std=c++17 quickstart.cpp -o quickstart \
       -I<install_prefix>/include -I<nlohmann_include_dir> \
       -L<install_prefix>/lib -lnopayloadclient -lcurl
   ./quickstart

.. code-block:: text

   example_pt -> /tmp/remote_pl_store/example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat

.. tip::
   A complete example program is available in the repository under
   ``examples/standalone.cpp``.

Clean Up
--------

.. code-block:: bash

   cli_npc deleteGlobalTag example_gt
   cli_npc deletePayloadType example_pt

Next Steps
----------

1. **Understand the Model**: Read :doc:`concepts`
2. **Use Your Own Setup**: Write a configuration file, see :doc:`configuration`
3. **More Workflows**: Locking, cloning, overriding and deleting in :doc:`usage`
