package main

import (
 "encoding/json"
 "net/http"
 "net/http/httptest"
 "path/filepath"
 "reflect"
 "testing"
)

func TestDiscovery(t *testing.T) {
 s,err:=openStore(filepath.Join(t.TempDir(),"auth.db"))
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 k,err:=signingKey(s)
 if err!=nil { t.Fatal(err) }
 c:=Config{Issuer:"https://auth.example.invalid",Resource:"https://gateway.example.invalid/mcp"}
 key:=publicJWK(&k.PublicKey)
 h:=discoveryHandler(c,key)
 request:=func(method,path string)*httptest.ResponseRecorder{
  w:=httptest.NewRecorder()
  h.ServeHTTP(w,httptest.NewRequest(method,path,nil))
  return w
 }
 w:=request("GET",discoveryPath)
 var m map[string]any
 if w.Code!=200 || json.Unmarshal(w.Body.Bytes(),&m)!=nil { t.Fatal("invalid discovery") }
 if m["issuer"]!=c.Issuer || m["jwks_uri"]!=c.Issuer+jwksPath || m["token_endpoint"]!=c.Issuer+"/token" { t.Fatal("incorrect endpoint metadata") }
 if !reflect.DeepEqual(m["code_challenge_methods_supported"],[]any{"S256"}) || !reflect.DeepEqual(m["scopes_supported"],[]any{"gateway.read"}) { t.Fatal("incorrect security metadata") }
 if _,ok:=m["registration_endpoint"];ok { t.Fatal("unexpected DCR advertisement") }
 w=request("GET",jwksPath)
 var j struct{ Keys []PublicJWK `json:"keys"` }
 if w.Code!=200 || json.Unmarshal(w.Body.Bytes(),&j)!=nil || len(j.Keys)!=1 || j.Keys[0]!=key { t.Fatal("invalid JWKS") }
 if request("POST",jwksPath).Code!=http.StatusMethodNotAllowed { t.Fatal("unexpected method accepted") }
 if request("POST","/token").Code!=http.StatusNotFound { t.Fatal("unfinished token endpoint exposed") }
}
