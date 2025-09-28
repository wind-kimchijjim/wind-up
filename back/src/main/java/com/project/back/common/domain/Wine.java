package com.project.back.common.domain;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.math.BigDecimal;
import java.time.LocalDateTime;

// Wine.java
@Entity
@Table(name = "wines")
@Getter @Setter @NoArgsConstructor @AllArgsConstructor
public class Wine {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "name", nullable = false, length = 100)
    private String name;

    @Column(name = "vintage")
    private Integer vintage;

    @Column(name = "winery", nullable = false, length = 100)
    private String winery;

    @Column(name = "country", nullable = false, length = 50)
    private String country;

    @Column(name = "region", nullable = false, length = 50)
    private String region;

    @Column(name = "type", nullable = false, length = 20)
    private String type;

    @Column(name = "price", nullable = false)
    private Integer price;

    @Column(name = "img_url", length = 2048)
    private String imgUrl;

    @Column(name = "abv", precision = 4, scale = 2)
    private BigDecimal abv;

    @Column(name = "description", columnDefinition = "TEXT")
    private String description;

    @Column(name = "description_ko ", columnDefinition = "TEXT")
    private String descriptionKo;

    @Column(name = "rating", precision = 3, scale = 2)
    private BigDecimal rating ;

    @Column(name = "expert_rating", precision = 3, scale = 2)
    private BigDecimal expertRating;

    @Column(name = "expert_rating_count")
    private Integer expertRatingCount;

    @Column(name = "sweet", nullable = false)
    private Integer sweet;

    @Column(name = "acidic", nullable = false)
    private Integer acidic;

    @Column(name = "tannic", nullable = false)
    private Integer tannic;

    @Column(name = "bold", nullable = false)
    private Integer bold;

    @Column(name = "fizzy", nullable = false)
    private Integer fizzy;

    @Column(name = "notes", columnDefinition = "TEXT")
    private String notes;

    @Column(name = "pairings", columnDefinition = "TEXT")
    private String pairings;

    @Column(name = "grapes", columnDefinition = "TEXT")
    private String grapes;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;
}