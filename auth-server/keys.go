package main

import (
 "crypto/rand"
 "crypto/rsa"
 "crypto/sha256"
 "crypto/x509"
 "encoding/base64"
 "errors"
 "math/big"
)

type PublicJWK struct {
 Kty string `json:"kty"`
 Use string `json:"use"`
 Alg string `json:"alg"`
 Kid string `json:"kid"`
 N string `json:"n"`
 E string `json:"e"`
}

func signingKey(s *Store) (*rsa.PrivateKey,error) {
 id:=[]byte("internal/signing-key/v1")
 raw,err:=s.Get(id)
 if errors.Is(err,ErrNotFound) {
  k,e:=rsa.GenerateKey(rand.Reader,2048)
  if e!=nil { return nil,e }
  e=s.Create(id,x509.MarshalPKCS1PrivateKey(k))
  if e!=nil && !errors.Is(e,ErrExists) { return nil,e }
  raw,err=s.Get(id)
 }
 if err!=nil { return nil,err }
 k,err:=x509.ParsePKCS1PrivateKey(raw)
 if err!=nil { return nil,err }
 if k.N.BitLen()<2048 || k.E!=65537 { return nil,errors.New("invalid signing key profile") }
 if err=k.Validate(); err!=nil { return nil,err }
 return k,nil
}

func publicJWK(k *rsa.PublicKey) PublicJWK {
 enc:=base64.RawURLEncoding.EncodeToString
 digest:=sha256.Sum256(x509.MarshalPKCS1PublicKey(k))
 return PublicJWK{"RSA","sig","RS256",enc(digest[:]),enc(k.N.Bytes()),enc(big.NewInt(int64(k.E)).Bytes())}
}
