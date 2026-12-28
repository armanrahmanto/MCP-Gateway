package main

import (
 "encoding/json"
 "net/http"
)

const discoveryPath = "/.well-known/oauth-authorization-server"
const jwksPath = "/.well-known/jwks.json"

// A3 fixture only: metadata describes the planned contract, not a live issuer.
func discoveryHandler(c Config, key PublicJWK) http.Handler {
 mux:=http.NewServeMux()
 write:=func(w http.ResponseWriter,v any) {
  w.Header().Set("Content-Type","application/json")
  w.Header().Set("Cache-Control","no-store")
  json.NewEncoder(w).Encode(v)
 }
 mux.HandleFunc("GET "+jwksPath,func(w http.ResponseWriter,r *http.Request){
  write(w,map[string]any{"keys":[]PublicJWK{key}})
 })
 mux.HandleFunc("GET "+discoveryPath,func(w http.ResponseWriter,r *http.Request){
  write(w,map[string]any{
   "issuer":c.Issuer,
   "authorization_endpoint":c.Issuer+"/authorize",
   "token_endpoint":c.Issuer+"/token",
   "revocation_endpoint":c.Issuer+"/revoke",
   "jwks_uri":c.Issuer+jwksPath,
   "response_types_supported":[]string{"code"},
   "grant_types_supported":[]string{"authorization_code","refresh_token"},
   "code_challenge_methods_supported":[]string{"S256"},
   "token_endpoint_auth_methods_supported":[]string{"none","client_secret_basic"},
   "scopes_supported":[]string{"gateway.read"},
  })
 })
 return mux
}
