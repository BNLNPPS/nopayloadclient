.. _concepts:

Core Concepts
=============

This page explains the terms used by the client and what happens behind an insert and a
lookup. The server side of the model is described in the
`Nopayloaddb architecture <https://bnlnpps.github.io/nopayloaddb/architecture.html>`_.

Data Model
----------

.. list-table::
   :widths: 22 78
   :header-rows: 1

   * - Term
     - Meaning
   * - **Payload**
     - A file with conditions data. Stored on a file system (not in the database).
   * - **Payload Type**
     - Category of a payload, identified by name (e.g. ``BeamSpot``). Shared by all global tags.
   * - **Payload IOV**
     - Database entry linking one payload file to its interval of validity.
   * - **Payload List**
     - All payload IOVs of one payload type inside one global tag. Created automatically by
       the client on the first insert.
   * - **Global Tag**
     - Named collection of payload lists. Represents a set of conditions for an experiment.

.. code-block:: text

   Global Tag ──> Payload List ──> Payload IOVs ──> payload files



Intervals of Validity
---------------------

An IOV is defined by its start and, optionally, its end. Each of them is a **(major, minor)**
pair of 64-bit integers, for example run number and lumi block, or a timestamp and ``0``.

- Pairs are ordered by the major number first, the minor number second: ``(7, 99) < (8, 0)``.
- An IOV without an end is **open-ended**, it stays valid until a later IOV takes over.
- An end before the start is rejected by the client (error code ``4``).
- A lookup at ``(major, minor)`` returns, for each payload type, the payload whose IOV
  contains that point.

.. code-block:: text

   payload A: start (7, 0), open-ended
   payload B: start (20, 0), open-ended

   lookup (5, 0)   ->  nothing
   lookup (11, 0)  ->  A
   lookup (25, 0)  ->  B

.. note::
   The server applies additional rules to boundaries and overlapping IOVs, depending on its
   ``CDB_IOV_MODE`` setting. See the
   `Nopayloaddb usage guide <https://bnlnpps.github.io/nopayloaddb/usage.html>`_.

Payload Store
-------------

Payload files are kept in a directory tree on a file system that writers and readers can
both access (e.g. a shared or distributed file system). Two configuration parameters control
it, see :doc:`configuration`:

- ``write_dir``: where inserted files are copied to
- ``read_dir_list``: where files are searched on lookup, in order

Inside the store, the location of a file is derived from its content:

.. code-block:: text

   <payload_type>/<md5[0:2]>/<md5[2:4]>/<md5>_<file_name>

   example_pt/30/28/30282323ff2e07d4e9718b6a4d952988_calib_v1.dat

- Only this **relative path** is saved in the database. The same database can therefore be
  used from sites that mount the store at different locations.
- Files with identical content and name are stored once, even if inserted several times.
- The names are not meant to be human-readable. Always obtain paths through a lookup.

What Happens on Insert
----------------------

``insertPayload`` performs these steps:

1. Compute the MD5 checksum of the local file.
2. Check that the global tag and the payload type exist.
3. Create a payload list for the payload type if the global tag has none yet.
4. Copy the file into ``write_dir``.
5. Create the payload IOV in the database and attach it to the payload list.

The file is copied **before** the database entry is created, so the database never points
to a file that could not be written. If the last step fails, the copied file stays in the
store and is reused by a later insert of the same file.

What Happens on Lookup
----------------------

``getUrlDict`` performs these steps:

1. Check that the global tag exists.
2. Ask the database for the payload IOVs valid at the requested ``(major, minor)``.
3. Turn each relative path into a full path, using the first directory of
   ``read_dir_list`` that contains the file.
4. Replace the paths of payload types that were overridden with ``override`` (C++ only).
5. Return a ``{payload type: full path}`` dictionary.

Responses from the database are cached for a short time, see :ref:`config-cache`.

Global Tag Status
-----------------

A global tag is created **unlocked** and can be locked to protect it:

.. list-table::
   :widths: 40 30 30
   :header-rows: 1

   * - Operation
     - Unlocked
     - Locked
   * - Look up payloads
     - yes
     - yes
   * - Insert a payload that does not overlap existing IOVs
     - yes
     - yes
   * - Insert a payload that overlaps existing IOVs
     - yes, existing IOVs are adjusted
     - no
   * - Delete a payload IOV
     - yes
     - yes
   * - Delete the global tag
     - yes
     - no

A locked global tag tolerates one kind of overlap, so that new conditions can still be
appended: a new open-ended IOV that starts after the latest open-ended one.

Use ``lockGlobalTag`` and ``unlockGlobalTag`` to switch between the two, see :doc:`usage`.

Next Steps
----------

- :doc:`configuration` to set up the payload directories
- :doc:`usage` for the operations in practice
