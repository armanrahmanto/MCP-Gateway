package main

import (
 "crypto"
 "crypto/rand"
 "crypto/rsa"
 "crypto/sha256"
 "encoding/base64"
 "encoding/json"
 "math/big"
 "path/filepath"
 "testing"
)

func TestSigningKey(t *testing.T) {
 path:=filepath.Join(t.TempDir(),"auth.db")
 s,err:=openStore(path)
 if err!=nil { t.Fatal(err) }
 k,err:=signingKey(s)
 if err!=nil { t.Fatal(err) }
 j:=publicJWK(&k.PublicKey)
 if err=s.Close(); err!=nil { t.Fatal(err) }
 s,err=openStore(path)
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 k,err=signingKey(s)
 if err!=nil || publicJWK(&k.PublicKey)!=j { t.Fatal("key not persistent",err) }
 n,err:=base64.RawURLEncoding.DecodeString(j.N)
 if err!=nil { t.Fatal(err) }
 e,err:=base64.RawURLEncoding.DecodeString(j.E)
 if err!=nil { t.Fatal(err) }
 pub:=rsa.PublicKey{N:new(big.Int).SetBytes(n),E:int(new(big.Int).SetBytes(e).Int64())}
 h:=sha256.Sum256([]byte("synthetic"))
 sig,err:=rsa.SignPKCS1v15(rand.Reader,k,crypto.SHA256,h[:])
 if err!=nil { t.Fatal(err) }
 if err=rsa.VerifyPKCS1v15(&pub,crypto.SHA256,h[:],sig); err!=nil { t.Fatal(err) }
 h[0]^=1
 if rsa.VerifyPKCS1v15(&pub,crypto.SHA256,h[:],sig)==nil { t.Fatal("tampered payload accepted") }
 raw,err:=json.Marshal(j)
 if err!=nil { t.Fatal(err) }
 var fields map[string]string
 if err=json.Unmarshal(raw,&fields); err!=nil || len(fields)!=6 { t.Fatal("unexpected JWK fields",err) }
}
func TestCorruptKeyFailsClosed(t *testing.T) {
 s,err:=openStore(filepath.Join(t.TempDir(),"auth.db"))
 if err!=nil { t.Fatal(err) }
 defer s.Close()
 if err=s.Create([]byte("internal/signing-key/v1"),[]byte("corrupt")); err!=nil { t.Fatal(err) }
 if _,err=signingKey(s); err==nil { t.Fatal("corrupt key accepted") }
}
