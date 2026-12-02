.. _troubleshooting:

Troubleshooting
===============

This page explains the response codes and lists common problems with their solutions.

.. _response-codes:

Response Codes
--------------

The ``code`` field of every response tells what kind of problem occurred. The ``msg`` field
starts with the matching name, followed by the details.

.. list-table::
   :widths: 10 28 62
   :header-rows: 1

   * - Code
     - Name in ``msg``
     - Meaning
   * - ``0``
     -
     - Success
   * - ``1``
     - ``BaseException``
     - Problem detected by the client: unknown global tag or payload type, payload file or
       directory not found, unknown command
   * - ``2``
     - ``PayloadException``
     - The local payload file could not be read
   * - ``3``
     - ``DataBaseException``
     - The database could not be reached, or it rejected the request
   * - ``4``
     - ``IOVException``
     - Invalid IOV: the end is before the start

**Example Error Response**

.. code-block:: json

   {
       "code": 1,
       "msg": "BaseException: no global tag with name 'example_gt' exists"
   }

Connection Problems
-------------------

**A Command Takes Minutes to Return**

The client is repeating a failing request and sleeping in between. Warnings like this one
appear in the log:

.. code-block:: text

   [WARNING] attempt 1/5 failed (curl error: Couldn't connect to server)

**Solutions:**

1. Wait for the final response, it contains the reason
2. Use ``"n_retries": 1`` in the configuration to get the error immediately, see
   :ref:`config-retries`

**Database Not Reachable**

.. code-block:: text

   DataBaseException: Request to globalTags failed after 5 tries. Last error: curl error: Couldn't connect to server

**Solutions:**

1. Check ``base_url`` and ``api_res`` with ``cli_npc getConfDict``
2. Verify that the service answers:

   .. code-block:: bash

      curl http://localhost:8000/api/cdb_rest/globalTags

3. Make sure ``base_url`` does not contain ``http://``

**Non-JSON Response**

.. code-block:: text

   DataBaseException: server returned a non-JSON response (http code 404): <!DOCTYPE HTML ...

Something answers at the configured address, but it is not the Nopayloaddb REST API.

**Solution:** Correct ``base_url`` and ``api_res``. Check for proxies or login pages in between.

Rejected Operations
-------------------

**Global Tag or Payload Type Does Not Exist**

.. code-block:: text

   BaseException: no global tag with name 'example_gt' exists
   BaseException: no payload type with name 'example_pt' exists

**Solutions:**

1. Check the spelling against ``cli_npc getGlobalTags`` and ``cli_npc getPayloadTypes``
2. Create the missing object with ``createGlobalTag`` or ``createPayloadType``
3. In C++, check that the right global tag is selected with ``getGlobalTag()``

**Global Tag Is Locked**

.. code-block:: text

   DataBaseException: Request to global-tags/example_gt/delete failed after 5 tries. Last error: http code 500, response: {"detail": "Global Tag is locked."}

A locked global tag cannot be deleted and its existing IOVs cannot be changed.

**Solution:** Unlock it with ``unlockGlobalTag``, or work on a clone, see :doc:`usage`.

**Object Already Exists**

Creating a global tag or payload type with a name that is already used returns code ``3``.

**Solution:** None needed if the existing object is the one you want.

**Invalid IOV**

.. code-block:: text

   IOVException: End of IOV comes before start

**Solution:** Check the order of the arguments: ``major_start minor_start major_end minor_end``.

Payload File Problems
---------------------

**Local File Cannot Be Opened**

.. code-block:: text

   PayloadException: Could not open file /tmp/calib_v1.dat

**Solution:** Check path and read permissions of the file passed to ``insertPayload``.

**Payload Directory Does Not Exist**

.. code-block:: text

   BaseException: remote payload directory /tmp/remote_pl_store/ does not exist

**Solution:** Create the ``write_dir`` of your configuration, or correct its value.

**Payload Not Found on Lookup**

.. code-block:: text

   BaseException: Could not find payload <example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat> in any of the following read dirs: /tmp/remote_pl_store/

The database knows the payload, but the file is in none of the ``read_dir_list`` directories.
A single missing file makes the whole lookup fail.

**Solutions:**

1. Check that ``read_dir_list`` contains the directory the payloads were written to
2. Check that every directory in the configuration ends with ``/``
3. Check that the file system is mounted, and that copies to other sites are complete

**Lookup Returns an Outdated Result**

Changes made by another process become visible when the cached answer expires.

**Solution:** Wait for ``cache_life_time`` seconds or call ``clearCache()``, see
:ref:`config-cache`.

Configuration Problems
----------------------

**File or Parameter Missing**

.. code-block:: text

   config file does not exist: /path/to/config.json
   config does not contain key <print_time_stamps>

**Solution:** Check ``NOPAYLOADCLIENT_CONF`` and make sure the file contains all parameters
listed in :doc:`configuration`.

**Program Aborts at Start**

.. code-block:: text

   terminating due to uncaught exception of type nlohmann::detail::parse_error
   terminating due to uncaught exception of type std::invalid_argument: Invalid logger choice

**Solutions:**

1. ``parse_error``: the file is not valid JSON. Remove comments and trailing commas.
2. ``invalid_argument``: ``logger`` or ``log_level`` has a value that is not supported.

Command Line Problems
---------------------

**Segmentation Fault**

``cli_npc`` crashes without a JSON response.

**Solutions:**

1. Check number and order of the arguments against :doc:`cli`
2. For ``createGlobalTag``, make sure the ``USER`` environment variable is set (it often is
   not inside containers):

   .. code-block:: bash

      export USER=$(whoami)

**Output Cannot Be Parsed as JSON**

Log messages and notices are printed to standard output as well.

**Solution:** Set ``NOPAYLOADCLIENT_CONF`` and use ``"logger": "syslog"``, see :doc:`cli`.

Getting Help
------------

If your problem is not covered here:

1. Set ``"log_level": "DEBUG"`` to see every request and response
2. Check the `GitHub Issues <https://github.com/BNLNPPS/nopayloadclient/issues>`_
3. For errors reported by the database, see the
   `Nopayloaddb documentation <https://bnlnpps.github.io/nopayloaddb/>`_
