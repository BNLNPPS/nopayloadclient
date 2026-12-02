.. _usage:

Usage Guide
===========

This guide shows the common operations, side by side for the command line tool ``cli_npc``
and the C++ library.

Getting Started
---------------

Before using the client, make sure that it is installed (:ref:`install`), that
``NOPAYLOADCLIENT_CONF`` points to your configuration (:doc:`configuration`) and that the
database is reachable.

**Response Format**

Every command and every method answers with a JSON object:

.. code-block:: json

   {"code": 0, "msg": "successfully created global tag"}

- ``code`` is ``0`` on success. Any other value is an error, see :ref:`response-codes`.
- ``msg`` contains the result, or the error text.

**C++ Setup**

The C++ examples below assume a client that works on the global tag ``example_gt``:

.. code-block:: cpp

   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

   nopayloadclient::NoPayloadClient client("example_gt");
   nlohmann::json resp;

Common Workflows
----------------

1. Checking the Connection
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc checkConnection

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.checkConnection();

.. code-block:: json

   {"code": 0, "msg": "connection is good"}

2. Preparing a Global Tag
~~~~~~~~~~~~~~~~~~~~~~~~~

A payload can only be inserted if its global tag and its payload type exist.

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc createGlobalTag example_gt
         cli_npc createPayloadType example_pt

         # list what exists
         cli_npc getGlobalTags
         cli_npc getPayloadTypes

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.createGlobalTag();               // creates "example_gt"
         resp = client.createPayloadType("example_pt");

         // list what exists
         resp = client.getGlobalTags();
         resp = client.getPayloadTypes();

Payload types are shared by all global tags, create each of them only once.

3. Inserting Payloads
~~~~~~~~~~~~~~~~~~~~~

**Open-Ended**

Valid from ``(major, minor) = (7, 0)`` until a later payload takes over:

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.insertPayload("example_pt", "/tmp/calib_v1.dat", 7, 0);

**With an End**

Valid from ``(7, 0)`` to ``(42, 0)``:

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0 42 0

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.insertPayload("example_pt", "/tmp/calib_v1.dat", 7, 0, 42, 0);

.. code-block:: json

   {"code": 0, "msg": "successfully inserted payload"}

The file is copied to the payload store, the original can be removed afterwards.

4. Looking Up Payloads
~~~~~~~~~~~~~~~~~~~~~~

Get the files that are valid at ``(major, minor) = (11, 0)``:

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc getUrlDict example_gt 11 0

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.getUrlDict(11, 0);
         if (resp["code"] == 0 && resp["msg"].contains("example_pt")) {
             std::string path = resp["msg"]["example_pt"];
         }

.. code-block:: json

   {
       "code": 0,
       "msg": {
           "example_pt": "/tmp/remote_pl_store/example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat"
       }
   }

- The result has one entry for each payload type with a valid payload.
- Payload types without a valid payload are missing from the result. If there is none at
  all, ``msg`` is ``null``.

**With IOV Details (C++ only)**

``getPayloadIOVs`` returns the checksum and the IOV boundaries in addition to the path:

.. code-block:: cpp

   resp = client.getPayloadIOVs(11, 0);

.. code-block:: json

   {
       "code": 0,
       "msg": {
           "example_pt": {
               "checksum": "30282323ff2e07d4e9718b6a4d952988",
               "major_iov_end": 9223372036854775807,
               "major_iov_start": 7,
               "minor_iov_end": 9223372036854775807,
               "minor_iov_start": 0,
               "payload_url": "/tmp/remote_pl_store/example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat",
               "size": null
           }
       }
   }

- An end of ``9223372036854775807`` marks an open-ended IOV.
- ``checksum`` is the MD5 sum of the file.
- ``size`` is ``null`` for payloads inserted with this client, it does not record the file size.

5. Locking a Global Tag
~~~~~~~~~~~~~~~~~~~~~~~

Lock a global tag when it is used for production. Its existing IOVs can no longer be changed
by inserts and it cannot be deleted, see :doc:`concepts`.

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc lockGlobalTag example_gt
         cli_npc unlockGlobalTag example_gt

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.lockGlobalTag();
         resp = client.unlockGlobalTag();

6. Cloning a Global Tag
~~~~~~~~~~~~~~~~~~~~~~~

Create a copy of a global tag with all its payloads, e.g. to prepare a new version of a
locked one. Cloning is available in C++ only.

.. code-block:: cpp

   resp = client.cloneGlobalTag("example_gt_v2");   // copy of "example_gt"
   client.setGlobalTag("example_gt_v2");            // continue working on the copy

The payload files are not duplicated, both global tags refer to the same files.

7. Testing a Local Payload
~~~~~~~~~~~~~~~~~~~~~~~~~~

``override`` replaces the file of one payload type with a local file, without touching the
database. This is useful to test a new calibration before inserting it. C++ only.

.. code-block:: cpp

   resp = client.override("example_pt", "/home/me/new_calib.dat");

   resp = client.getUrlDict(11, 0);
   // {"code": 0, "msg": {"example_pt": "/home/me/new_calib.dat"}}

- The override is valid for this client object only and for all IOVs.
- The file must exist when ``override`` is called.
- It only replaces payload types that the lookup returns. A payload type without a valid
  payload in the global tag stays absent.

8. Deleting
~~~~~~~~~~~

**A Payload IOV**

Give the payload type and the exact start and end of the IOV:

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc deletePayloadIOV example_gt example_pt 7 0 42 0

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.deletePayloadIOV("example_pt", 7, 0, 42, 0);

         // open-ended IOV: only the start
         resp = client.deletePayloadIOV("example_pt", 7, 0);

The command line tool cannot delete open-ended IOVs, see :ref:`cli-limitations`.

**A Global Tag**

Removes the global tag together with its payload IOVs. Fails if the global tag is locked.

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc deleteGlobalTag example_gt

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.deleteGlobalTag();

**A Payload Type**

Fails as long as any global tag holds payload IOVs of this type. Delete those first.

.. tabs::

   .. group-tab:: Command Line

      .. code-block:: bash

         cli_npc deletePayloadType example_pt

   .. group-tab:: C++

      .. code-block:: cpp

         resp = client.deletePayloadType("example_pt");

.. note::
   Deleting only removes database entries. Payload files stay in the payload store.


Next Steps
----------

- :doc:`cli` lists all commands of ``cli_npc``
- :doc:`cpp_api` lists all methods of ``NoPayloadClient``