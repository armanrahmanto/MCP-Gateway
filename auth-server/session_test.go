package main

import (
 "net/http"
 "net/http/httptest"
 "net/url"
 "path/filepath"
 "strings"
 "testing"
 "time"
)

func TestLoginSession(t *testing.T) {
 s,err:=openStore(filepath.Join(t.TempDir(),"auth.db"))
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 password:="synthetic-operator-password"
 record,err:=passwordRecord(password)
 if err!=nil { t.Fatal(err) }
 a,err:=newOperatorAuth(record)
 if err!=nil { t.Fatal(err) }
 issuer:="https://auth.example.invalid"
 h:=loginHandler(s,a,issuer)
 login:=func(origin string,old *http.Cookie)*httptest.ResponseRecorder{
  r:=httptest.NewRequest("POST",issuer+"/login",strings.NewReader(url.Values{"password":{password}}.Encode()))
  r.Header.Set("Content-Type","application/x-www-form-urlencoded")
  r.Header.Set("Origin",origin)
  if old!=nil { r.AddCookie(old) }
  w:=httptest.NewRecorder()
  h.ServeHTTP(w,r)
  return w
 }
 if login("https://other.example.invalid",nil).Code!=403 { t.Fatal("cross-origin login accepted") }
 w:=login(issuer,nil)
 if w.Code!=204 || len(w.Result().Cookies())!=1 { t.Fatal("login failed",w.Code) }
 c:=w.Result().Cookies()[0]
 if !c.Secure || !c.HttpOnly || c.Path!="/" || c.Domain!="" || c.SameSite!=http.SameSiteStrictMode { t.Fatal("unsafe cookie") }
 r:=httptest.NewRequest("GET",issuer+"/authorize",nil)
 r.AddCookie(c)
 if sub,e:=authenticatedSubject(s,r,time.Now());e!=nil || sub!="operator" { t.Fatal("session rejected",e) }
 if _,e:=authenticatedSubject(s,r,time.Now().Add(sessionTTL));e==nil { t.Fatal("expired session accepted") }
 if login(issuer,c).Code!=204 { t.Fatal("session renewal failed") }
 if _,e:=authenticatedSubject(s,r,time.Now());e==nil { t.Fatal("old session accepted") }
}
