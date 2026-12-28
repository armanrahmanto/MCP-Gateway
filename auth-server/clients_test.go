package main

import (
 "bytes"
 "path/filepath"
 "testing"
)

func TestClientRegistry(t *testing.T) {
 s,err:=openStore(filepath.Join(t.TempDir(),"auth.db"))
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 redirect:="https://client.example.invalid/callback"
 c,secret,err:=registerClient(s,redirect)
 if err!=nil { t.Fatal(err) }
 got,err:=getClient(s,c.ID)
 if err!=nil || !got.authenticate(secret) || got.authenticate("wrong") { t.Fatal("client authentication failed",err) }
 raw,err:=s.Get([]byte("client/"+c.ID))
 if err!=nil || bytes.Contains(raw,[]byte(secret)) { t.Fatal("plaintext secret stored",err) }
 if !got.allowsRedirect(redirect) || got.allowsRedirect(redirect+"/") || got.allowsRedirect(redirect+"?x=1") { t.Fatal("redirect matching failed") }
 if !got.allowsScope("gateway.read") || got.allowsScope("gateway.write") || got.allowsScope("") { t.Fatal("scope restriction failed") }
 for _,uri:=range []string{"http://client.example.invalid/callback","https://user@client.example.invalid/callback","https://client.example.invalid/callback#","/callback"} {
  if _,_,err=registerClient(s,uri);err==nil { t.Errorf("accepted invalid redirect %q",uri) }
 }
 if _,err=getClient(s,"unknown");err==nil { t.Fatal("unknown client accepted") }
}
