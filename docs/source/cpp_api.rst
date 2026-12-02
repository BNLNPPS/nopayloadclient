.. _cpp-api:

C++ API
=======

The library is used through one class, ``nopayloadclient::NoPayloadClient``. This page lists
its methods. For compiling and linking, see :ref:`link-your-code`.

.. code-block:: cpp

   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

.. contents:: Table of Contents
   :local:
   :depth: 1

Creating a Client
-----------------

.. code-block:: cpp

   nopayloadclient::NoPayloadClient client;                // no global tag selected yet
   nopayloadclient::NoPayloadClient client("example_gt");  // works on "example_gt"

- The constructor reads the configuration file, see :doc:`configuration`.
- If the file is missing or incomplete, the constructor **terminates the program**.
- Creating a client does not contact the database. The global tag does not need to exist yet.

Return Values
-------------

Every method returns a ``nlohmann::json`` object with two fields:

.. code-block:: json

   {"code": 0, "msg": "..."}

.. code-block:: cpp

   nlohmann::json resp = client.getUrlDict(11, 0);
   if (resp["code"] != 0) {
       std::cerr << resp["msg"] << std::endl;   // error text
   }

- ``code`` is ``0`` on success, see :ref:`response-codes` for the other values.
- ``msg`` is the result described in the tables below, or the error text.
- Errors of the client and the database are reported through ``code``, not thrown.

In the tables below, IOV arguments (``major``, ``minor``, ...) are of type ``long long``, all
other arguments are ``const std::string&``.

Global Tag Selection
--------------------

Read and write operations refer to the currently selected global tag.

.. list-table::
   :widths: 36 40 24
   :header-rows: 1

   * - Method
     - Description
     - ``msg`` on success
   * - ``setGlobalTag(name)``
     - Select the global tag for the following calls. Its existence is not checked here.
     - Confirmation text
   * - ``getGlobalTag()``
     - Name of the selected global tag
     - Name

Reading
-------

.. list-table::
   :widths: 36 40 24
   :header-rows: 1

   * - Method
     - Description
     - ``msg`` on success
   * - ``getUrlDict(major, minor)``
     - Full paths of the payload files valid at the given IOV
     - ``{type: path}``, or ``null`` if empty
   * - ``getPayloadIOVs(major, minor)``
     - Like ``getUrlDict``, with checksum and IOV boundaries for each payload
     - ``{type: {...}}``, or ``null`` if empty
   * - ``override(pl_type, file_url)``
     - Let the two methods above return ``file_url`` for this payload type. Local to this
       object, nothing is written to the database.
     - Confirmation text

Fields of a ``getPayloadIOVs`` entry: ``payload_url``, ``checksum``, ``size``,
``major_iov_start``, ``minor_iov_start``, ``major_iov_end``, ``minor_iov_end``. See
:doc:`usage` for an example.

Writing
-------

**Global Tags**

Methods without ``name`` act on the selected global tag.

.. list-table::
   :widths: 44 56
   :header-rows: 1

   * - Method
     - Description
   * - ``createGlobalTag()``, ``createGlobalTag(name)``
     - Create an unlocked global tag. The author is taken from the ``USER`` environment
       variable, which must be set.
   * - ``lockGlobalTag()``, ``lockGlobalTag(name)``
     - Lock a global tag
   * - ``unlockGlobalTag()``, ``unlockGlobalTag(name)``
     - Unlock a global tag
   * - ``cloneGlobalTag(target)``, ``cloneGlobalTag(source, target)``
     - Copy a global tag with all its payload IOVs to the new, unlocked global tag
       ``target``. Fails if ``target`` exists.
   * - ``deleteGlobalTag()``, ``deleteGlobalTag(name)``
     - Delete a global tag and its payload IOVs. Fails if it is locked.

**Payload Types**

.. list-table::
   :widths: 44 56
   :header-rows: 1

   * - Method
     - Description
   * - ``createPayloadType(pl_type)``
     - Create a payload type
   * - ``deletePayloadType(pl_type)``
     - Delete a payload type. Fails while any global tag holds payload IOVs of this type.

**Payloads**

.. list-table::
   :widths: 44 56
   :header-rows: 1

   * - Method
     - Description
   * - ``insertPayload(pl_type, file_url, major_start, minor_start)``
     - Insert a file with an open-ended IOV into the selected global tag
   * - ``insertPayload(pl_type, file_url, major_start, minor_start, major_end, minor_end)``
     - Insert a file with a bounded IOV
   * - ``deletePayloadIOV(pl_type, major_start, minor_start)``
     - Delete the open-ended IOV starting at the given point
   * - ``deletePayloadIOV(pl_type, major_start, minor_start, major_end, minor_end)``
     - Delete the IOV with exactly these boundaries

All writing methods return a confirmation text in ``msg``.

Helpers
-------

.. list-table::
   :widths: 30 44 26
   :header-rows: 1

   * - Method
     - Description
     - ``msg`` on success
   * - ``checkConnection()``
     - Test that the database answers
     - Confirmation text
   * - ``getGlobalTags()``
     - All global tags as delivered by the database
     - List of objects
   * - ``getPayloadTypes()``
     - All payload types as delivered by the database
     - List of objects
   * - ``getSize()``
     - Number of global tags, payload types and attached IOVs
     - ``{n_global_tag, n_pt, n_iov_attached}``
   * - ``getConfDict()``
     - The configuration in use
     - Configuration object
   * - ``clearCache()``
     - Forget all cached database answers, see :ref:`config-cache`
     - Confirmation text

A client can also be printed, ``std::cout << client`` shows its configuration.

Complete Example
----------------

.. code-block:: cpp

   #include <cstdlib>
   #include <iostream>
   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

   using nlohmann::json;

   // stop at the first error
   void check(const json& resp) {
       if (resp["code"] != 0) {
           std::cerr << "error " << resp["code"] << ": " << resp["msg"] << std::endl;
           std::exit(1);
       }
   }

   int main() {
       nopayloadclient::NoPayloadClient client("example_gt");

       check(client.createGlobalTag());
       check(client.createPayloadType("example_pt"));
       check(client.insertPayload("example_pt", "/tmp/calib_v1.dat", 7, 0));
       check(client.lockGlobalTag());

       json resp = client.getUrlDict(11, 0);
       check(resp);
       std::cout << resp["msg"].dump(4) << std::endl;
       return 0;
   }
