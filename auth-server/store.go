package main

import (
 "errors"
 "os"
 "path/filepath"
 "time"

 bolt "go.etcd.io/bbolt"
)

type Store struct { db *bolt.DB }
var records = []byte("records-v1")
var ErrNotFound = errors.New("record not found")
var ErrExists = errors.New("record already exists")

func openStore(path string) (*Store,error) {
 if err := os.MkdirAll(filepath.Dir(path),0700); err != nil { return nil,err }
 db,err := bolt.Open(path,0600,&bolt.Options{Timeout:time.Second})
 if err != nil { return nil,err }
 if err = os.Chmod(path,0600); err != nil { db.Close(); return nil,err }
 if err = db.Update(func(tx *bolt.Tx) error { _,e:=tx.CreateBucketIfNotExists(records); return e }); err != nil { db.Close(); return nil,err }
 return &Store{db},nil
}
func (s *Store) Close() error { return s.db.Close() }
func (s *Store) Create(key,value []byte) error {
 if len(key)==0 || len(value)==0 { return errors.New("empty record") }
 return s.db.Update(func(tx *bolt.Tx) error {
  b:=tx.Bucket(records)
  if b.Get(key)!=nil { return ErrExists }
  return b.Put(key,value)
 })
}
func (s *Store) Get(key []byte) ([]byte,error) {
 var out []byte
 err:=s.db.View(func(tx *bolt.Tx) error {
  v:=tx.Bucket(records).Get(key)
  if v==nil { return ErrNotFound }
  out=append([]byte(nil),v...)
  return nil
 })
 return out,err
}
func (s *Store) Consume(key []byte) ([]byte,error) {
 var out []byte
 err:=s.db.Update(func(tx *bolt.Tx) error {
  b:=tx.Bucket(records)
  v:=b.Get(key)
  if v==nil { return ErrNotFound }
  out=append([]byte(nil),v...)
  return b.Delete(key)
 })
 if err!=nil { return nil,err }
 return out,nil
}
