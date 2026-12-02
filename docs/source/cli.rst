.. _cli:

Command Line Interface
======================

``cli_npc`` gives access to the client from a shell. It is installed together with the
library, see :ref:`install`.

.. code-block:: bash

   cli_npc <command> [<arguments>]

**Example**

.. code-block:: bash

   export NOPAYLOADCLIENT_CONF=/path/to/config.json
   cli_npc getUrlDict example_gt 11 0

Output
------

Every command prints a JSON object to standard output:

.. code-block:: json

   {
       "code": 0,
       "msg": "connection is good"
   }

- ``code`` is ``0`` on success, see :ref:`response-codes` for the other values.
- ``msg`` is the result or the error text.

.. warning::
   The **exit status is 0 even if the command failed**. In scripts, test the ``code`` field
   of the output instead of ``$?``.

Command Overview
----------------

.. list-table::
   :widths: 24 42 34
   :header-rows: 1

   * - Command
     - Arguments
     - Description
   * - ``checkConnection``
     -
     - Test that the database answers
   * - ``getConfDict``
     -
     - Show the configuration in use
   * - ``getSize``
     -
     - Count global tags, payload types and IOVs
   * - ``getGlobalTags``
     -
     - List all global tags
   * - ``createGlobalTag``
     - ``<gt>``
     - Create an unlocked global tag
   * - ``lockGlobalTag``
     - ``<gt>``
     - Lock a global tag
   * - ``unlockGlobalTag``
     - ``<gt>``
     - Unlock a global tag
   * - ``deleteGlobalTag``
     - ``<gt>``
     - Delete an unlocked global tag
   * - ``getPayloadTypes``
     -
     - List all payload types
   * - ``createPayloadType``
     - ``<type>``
     - Create a payload type
   * - ``deletePayloadType``
     - ``<type>``
     - Delete a payload type without IOVs
   * - ``insertPayload``
     - ``<gt> <type> <file> <major_start> <minor_start> [<major_end> <minor_end>]``
     - Insert a payload file
   * - ``getUrlDict``
     - ``<gt> <major> <minor>``
     - Look up the valid payload files
   * - ``deletePayloadIOV``
     - ``<gt> <type> <major_start> <minor_start> <major_end> <minor_end>``
     - Delete a payload IOV

``<gt>`` is a global tag name, ``<type>`` a payload type name. All IOV arguments are integers.

Service Commands
----------------

**checkConnection**

.. code-block:: bash

   cli_npc checkConnection

**getConfDict**

Prints the content of the configuration file in use, see :doc:`configuration`.

.. code-block:: bash

   cli_npc getConfDict

**getSize**

.. code-block:: bash

   cli_npc getSize

.. code-block:: json

   {
       "code": 0,
       "msg": {
           "n_global_tag": 1,
           "n_iov_attached": 1,
           "n_pt": 1
       }
   }

Global Tag Commands
-------------------

**getGlobalTags**

.. code-block:: bash

   cli_npc getGlobalTags

.. code-block:: json

   {
       "code": 0,
       "msg": [
           {
               "id": 1,
               "name": "example_gt",
               "payload_iov_count": 1,
               "payload_lists_count": 1,
               "status": "unlocked"
           }
       ]
   }

The entries are passed on as delivered by the database and can contain more fields.

**createGlobalTag, lockGlobalTag, unlockGlobalTag, deleteGlobalTag**

.. code-block:: bash

   cli_npc createGlobalTag example_gt
   cli_npc lockGlobalTag example_gt
   cli_npc unlockGlobalTag example_gt
   cli_npc deleteGlobalTag example_gt

- ``createGlobalTag`` records the ``USER`` environment variable as the author. The variable
  must be set.
- ``deleteGlobalTag`` also removes the payload IOVs of the global tag. It fails on a locked
  global tag.

Payload Type Commands
---------------------

**getPayloadTypes**

.. code-block:: bash

   cli_npc getPayloadTypes

.. code-block:: json

   {
       "code": 0,
       "msg": [
           {
               "id": 1,
               "name": "example_pt"
           }
       ]
   }

**createPayloadType, deletePayloadType**

.. code-block:: bash

   cli_npc createPayloadType example_pt
   cli_npc deletePayloadType example_pt

``deletePayloadType`` fails while any global tag holds payload IOVs of this type.

Payload Commands
----------------

**insertPayload**

.. code-block:: bash

   # open-ended, valid from (7, 0)
   cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0

   # valid from (7, 0) to (42, 0)
   cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0 42 0

.. code-block:: json

   {
       "code": 0,
       "msg": "successfully inserted payload"
   }

The global tag and the payload type must exist. The file is copied to the ``write_dir`` of
the configuration.

**getUrlDict**

.. code-block:: bash

   cli_npc getUrlDict example_gt 11 0

.. code-block:: json

   {
       "code": 0,
       "msg": {
           "example_pt": "/tmp/remote_pl_store/example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat"
       }
   }

``msg`` is ``null`` if no payload is valid at the requested IOV.

**deletePayloadIOV**

.. code-block:: bash

   cli_npc deletePayloadIOV example_gt example_pt 7 0 42 0

Start and end must be exactly those of the IOV.

Use in Scripts
--------------

.. code-block:: bash

   #!/bin/bash
   export NOPAYLOADCLIENT_CONF=/path/to/config.json

   resp=$(cli_npc getUrlDict example_gt 11 0)

   if [ "$(echo "$resp" | jq '.code')" != "0" ]; then
       echo "lookup failed: $(echo "$resp" | jq -r '.msg')" >&2
       exit 1
   fi

   calib_file=$(echo "$resp" | jq -r '.msg.example_pt')
   echo "using $calib_file"

.. note::
   Standard output only contains pure JSON if nothing else is printed there. Set
   ``NOPAYLOADCLIENT_CONF`` (a notice is printed otherwise) and use ``"logger": "syslog"`` in
   the configuration to redirect log messages.

