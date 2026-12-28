package main

import (
 "path/filepath"
 "strings"
 "testing"
 "time"
)

func TestConsent(t *testing.T) {
 s,err:=openStore(filepath.Join(t.TempDir(),"auth.db"))
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 c,_,err:=registerClient(s,"https://client.example.invalid/callback")
 if err!=nil { t.Fatal(err) }
 now:=time.Now()
 create:=func()(string,string){
  t.Helper()
  session,csrf,e:=createConsent(s,c,"operator",c.RedirectURI,"gateway.read",strings.Repeat("A",43),"state",now)
  if e!=nil { t.Fatal(e) }
  return session,csrf
 }
 session,csrf:=create()
 if _,err=resolveConsent(s,session,"wrong","operator",true,now);err==nil { t.Fatal("bad CSRF accepted") }
 if _,err=resolveConsent(s,session,csrf,"other",true,now);err==nil { t.Fatal("wrong subject accepted") }
 got,err:=resolveConsent(s,session,csrf,"operator",true,now)
 if err!=nil || got.ClientID!=c.ID || got.State!="state" { t.Fatal("valid consent rejected",err) }
 if _,err=resolveConsent(s,session,csrf,"operator",true,now);err==nil { t.Fatal("replay accepted") }
 session,csrf=create()
 if _,err=resolveConsent(s,session,csrf,"operator",false,now);err==nil { t.Fatal("denial accepted") }
 if _,err=resolveConsent(s,session,csrf,"operator",true,now);err==nil { t.Fatal("denial replay accepted") }
 session,csrf=create()
 if _,err=resolveConsent(s,session,csrf,"operator",true,now.Add(5*time.Minute));err==nil { t.Fatal("expired consent accepted") }
}
