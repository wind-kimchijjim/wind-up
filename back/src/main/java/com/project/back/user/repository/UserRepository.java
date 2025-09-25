package com.project.back.user.repository;

import com.project.back.common.domain.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

public interface UserRepository extends JpaRepository<User, UUID> {
    Optional<User> findByProviderSub(String providerSub);

    Collection<User> findAllByUuidIn(Set<UUID> uuids);

    Optional<User> findByUuid(UUID userUuid);
}
