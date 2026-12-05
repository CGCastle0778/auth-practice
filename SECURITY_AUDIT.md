| Protection             | Who / What          | Request (method + path) | Status / Result | Conclusion                         |
|------------------------|---------------------|--------------------------|-----------------|------------------------------------|
| Safe password storage  | users table         | DB query (SELECT …)      | scrypt hashes   | No plaintext passwords in DB       |

| Protection      | Who / What | Request        | Status / Result                                     | Conclusion                                      |
|-----------------|-----------|----------------|------------------------------------------------------|-------------------------------------------------|
| Authentication  | anonymous | POST /recipes  | 401 Unauthorized – "missing or invalid Authorization header" | Anonymous users cannot create recipes. |

| Protection      | Who / What    | Request        | Status / Result | Conclusion                                      |
|-----------------|--------------|----------------|-----------------|-------------------------------------------------|
| Authentication  | otheruser    | POST /recipes  | 201 Created     | Authenticated user can create a recipe.         |

| Protection       | Who / What         | Request             | Status / Result | Conclusion                                      |
|------------------|--------------------|---------------------|-----------------|-------------------------------------------------|
| Authorization    | admin (non-owner?) | DELETE /recipes/4   | 204 No Content  | Admins can delete this recipe.                  |

| Protection       | Who / What          | Request             | Status / Result                                             | Conclusion                                           |
|------------------|---------------------|---------------------|-------------------------------------------------------------|------------------------------------------------------|
| Authorization    | otheruser (non-owner user)      | DELETE /recipes/<id>| 403 Forbidden – "you do not have permission to delete..."   | Non-owners cannot delete recipes they don’t own.    |

| Protection       | Who / What                 | Request             | Status / Result | Conclusion                                |
|------------------|----------------------------|---------------------|-----------------|-------------------------------------------|
| Authorization    | owner1 (admin, owner)     | DELETE /recipes/2   | 204 No Content  | Authorized user can delete this recipe.   |

| Protection       | What was tested             | Request        | Status / Result | Conclusion                                   |
|------------------|-----------------------------|----------------|-----------------|----------------------------------------------|
| Regression test  | Old cross-user delete exploit | DELETE /... | 403 / 404       | Previous exploit no longer works.           |

| Protection       | What was tested                     | Request              | Status / Result                              | Conclusion                                                    |
|------------------|-------------------------------------|----------------------|----------------------------------------------|---------------------------------------------------------------|
| Regression test  | Old misuse of POST on recipe detail | POST /recipes/2      | 405 Method Not Allowed (GET/PATCH/DELETE only) | Previous POST-based exploit path is no longer available.    |